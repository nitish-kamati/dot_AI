"""
Interview Service
Responsibility: Drives the core mock interview session state transitions.
Coordinates question synthesis, answer logs, transcription, and evaluations.
"""
import logging
import json
from typing import List, Optional, Dict, Any

from database.connection import DatabaseManager
from src.models.interview import JobRole, InterviewSession, Question, Answer
from src.models.feedback import Feedback, PerformanceMetrics
from src.models.resume import ParsedResumeData
from src.repositories.interview_repository import InterviewRepository
from src.repositories.feedback_repository import FeedbackRepository

from src.ai.client_factory import AIClientFactory
from src.ai.response_validator import JSONResponseValidator
from src.ai.question_gen import QuestionGenerator
from src.ai.evaluator import AnswerEvaluator
from src.ai.feedback_gen import FeedbackGenerator

logger = logging.getLogger(__name__)

class InterviewService:
    """Manages active session parameters, question sequences, and answer grading pipelines."""
    
    def __init__(self, interview_repo: InterviewRepository, feedback_repo: FeedbackRepository):
        self.interview_repo = interview_repo
        self.feedback_repo = feedback_repo
        
        # Initialize AI components
        self.llm_client = AIClientFactory.get_client()
        self.validator = JSONResponseValidator()
        self.question_generator = QuestionGenerator(self.llm_client, self.validator)
        self.evaluator = AnswerEvaluator(self.llm_client, self.validator)
        self.feedback_generator = FeedbackGenerator(self.llm_client, self.validator)

    def get_available_roles(self) -> List[JobRole]:
        """Fetch pre-populated job titles and descriptions."""
        db = DatabaseManager().get_session()
        try:
            return self.interview_repo.get_all_job_roles(db)
        except Exception as e:
            logger.error(f"Error fetching available job roles: {e}")
            return []
        finally:
            db.close()

    def start_session(
        self, user_id: int, resume_id: int, job_role_id: int,
        difficulty: str, interview_type: str, total_questions: int,
        voice_mode: bool, time_limit_sec: int
    ) -> Optional[InterviewSession]:
        """Creates and persists a new InterviewSession based on user configurations."""
        logger.info(f"Initializing session for user {user_id}, role {job_role_id}")
        db = DatabaseManager().get_session()
        try:
            session = InterviewSession(
                user_id=user_id,
                resume_id=resume_id,
                job_role_id=job_role_id,
                difficulty=difficulty,
                interview_type=interview_type,
                total_questions=total_questions,
                voice_mode=voice_mode,
                time_limit_sec=time_limit_sec,
                status="IN_PROGRESS"
            )
            self.interview_repo.save(db, session)
            db.commit()
            
            # Eager load session details before returning
            return self.interview_repo.get_session_details(db, session.id)
        except Exception as e:
            db.rollback()
            logger.error(f"Error starting interview session: {e}")
            raise e
        finally:
            db.close()

    def get_next_question(self, session_id: int) -> Optional[Question]:
        """
        Generates or retrieves the next interview question.
        Checks session count limits before synthesizing.
        """
        logger.info(f"Generating or fetching question for session: {session_id}")
        db = DatabaseManager().get_session()
        try:
            session = self.interview_repo.get_session_details(db, session_id)
            if not session:
                logger.error(f"Session ID {session_id} not found.")
                return None
                
            existing_questions = self.interview_repo.get_questions_by_session(db, session_id)
            
            # Determine target round based on answered question count
            answered_count = db.query(Answer).join(Question).filter(Question.session_id == session_id).count()
            current_round = answered_count + 1
            
            if current_round > session.total_questions:
                logger.info(f"Session {session_id} has already completed all {session.total_questions} questions.")
                return None
                
            # If the question for this round has already been generated, return it
            for q in existing_questions:
                if q.round_number == current_round:
                    return q
                    
            # Determine question category sequentially or based on session type
            category_mapping = {
                "TECHNICAL": "TECHNICAL",
                "HR": "HR",
                "BEHAVIORAL": "BEHAVIORAL"
            }
            target_category = "TECHNICAL"
            
            if session.interview_type in category_mapping:
                target_category = category_mapping[session.interview_type]
            else:
                # MIXED mode - cycle through categories
                categories = ["TECHNICAL", "PROJECT_DISCUSSION", "BEHAVIORAL", "HR"]
                target_category = categories[(current_round - 1) % len(categories)]
                
            # Compile resume context
            parsed_resume = db.query(ParsedResumeData).filter(ParsedResumeData.resume_id == session.resume_id).first()
            resume_context = "{}"
            if parsed_resume:
                resume_context = json.dumps({
                    "skills": parsed_resume.skills or [],
                    "programming_languages": parsed_resume.programming_languages or [],
                    "frameworks": parsed_resume.frameworks or [],
                    "experience_level": parsed_resume.experience_level or "Not specified",
                    "technical_domain": parsed_resume.technical_domain or "Not specified",
                    "projects": parsed_resume.projects or [],
                    "strong_skills": parsed_resume.strong_skills or [],
                    "weak_areas": parsed_resume.weak_areas or []
                })
                
            # Gather previously asked question texts
            asked_texts = [q.question_text for q in existing_questions]
            
            # Generate via AI QuestionGenerator
            gen_dict = self.question_generator.generate_interview_question(
                candidate_profile_json=resume_context,
                job_title=session.job_role.title,
                job_desc=session.job_role.base_description,
                difficulty=session.difficulty,
                category=target_category,
                asked_questions=asked_texts
            )
            
            question_text = gen_dict.get("question_text", "Sample question?")
            category_result = gen_dict.get("category", target_category)
            
            # Save the generated Question
            q = Question(
                session_id=session_id,
                question_text=question_text,
                round_number=current_round,
                question_category=category_result
            )
            self.interview_repo.save_question(db, q)
            db.commit()
            
            # Return fresh copy
            return db.get(Question, q.id)
        except Exception as e:
            db.rollback()
            logger.error(f"Error in get_next_question: {e}")
            raise e
        finally:
            db.close()

    def record_and_evaluate_answer(
        self, question_id: int, response_text: str, audio_file_path: Optional[str] = None, duration_sec: int = 0
    ) -> Optional[Answer]:
        """
        Stores user answer response (text/audio) in database.
        """
        logger.info(f"Submitting answer for question: {question_id}")
        db = DatabaseManager().get_session()
        try:
            # Check if answer already exists to prevent duplicate key constraint
            existing_ans = db.query(Answer).filter(Answer.question_id == question_id).first()
            if existing_ans:
                existing_ans.response_text = response_text
                existing_ans.audio_file_path = audio_file_path
                existing_ans.response_duration_sec = duration_sec
                ans = existing_ans
            else:
                ans = Answer(
                    question_id=question_id,
                    response_text=response_text,
                    audio_file_path=audio_file_path,
                    response_duration_sec=duration_sec
                )
                self.interview_repo.save_answer(db, ans)
            db.commit()
            
            # Return active copy
            return db.get(Answer, ans.id)
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving answer: {e}")
            raise e
        finally:
            db.close()

    def evaluate_answer_ai(self, answer_id: int) -> Optional[Feedback]:
        """Evaluates a submitted answer using LLM grading criteria."""
        logger.info(f"Triggering AI evaluation for answer {answer_id}")
        db = DatabaseManager().get_session()
        try:
            ans = db.get(Answer, answer_id)
            if not ans:
                logger.error(f"Answer ID {answer_id} not found in DB.")
                return None
                
            # If the user skipped the question, save baseline empty feedback immediately
            if ans.response_text.strip() in ["", "Skipped", "SKIPPED"]:
                fb = Feedback(
                    answer_id=ans.id,
                    technical_score=0.0,
                    communication_score=0.0,
                    completeness_score=0.0,
                    relevance_score=0.0,
                    confidence_score=0.0,
                    strengths=["Answer skipped by candidate."],
                    weaknesses=["No content provided to evaluate."],
                    missing_concepts=[],
                    improvement_suggestions="Please attempt the question next time to receive structured feedback.",
                    ideal_answer="Candidate did not answer this question."
                )
                db.add(fb)
                db.commit()
                return db.get(Feedback, fb.id)
            
            # Eager load session details
            session = self.interview_repo.get_session_details(db, ans.question.session_id)
            resume_id = session.resume_id
            parsed_resume = db.query(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id).first()
            
            resume_context = ""
            if parsed_resume:
                resume_context = f"Skills: {parsed_resume.skills or []}. Experience: {parsed_resume.experience or []}. Projects: {parsed_resume.projects or []}. Gaps: {parsed_resume.weak_areas or []}."
            
            # Call evaluator
            eval_dict = self.evaluator.evaluate_response(
                question_text=ans.question.question_text,
                answer_text=ans.response_text,
                candidate_resume_context=resume_context,
                job_title=session.job_role.title,
                job_desc=session.job_role.base_description,
                difficulty=session.difficulty,
                interview_type=session.interview_type
            )
            
            # Save Feedback
            existing_fb = db.query(Feedback).filter(Feedback.answer_id == ans.id).first()
            if existing_fb:
                existing_fb.technical_score = eval_dict.get("technical_score", 0.0)
                existing_fb.communication_score = eval_dict.get("communication_score", 0.0)
                existing_fb.completeness_score = eval_dict.get("completeness_score", 0.0)
                existing_fb.relevance_score = eval_dict.get("relevance_score", 0.0)
                existing_fb.confidence_score = eval_dict.get("confidence_score", 0.0)
                existing_fb.strengths = eval_dict.get("strengths")
                existing_fb.weaknesses = eval_dict.get("weaknesses")
                existing_fb.missing_concepts = eval_dict.get("missing_concepts")
                existing_fb.improvement_suggestions = eval_dict.get("improvement_suggestions")
                existing_fb.ideal_answer = eval_dict.get("ideal_answer")
                fb = existing_fb
            else:
                fb = Feedback(
                    answer_id=ans.id,
                    technical_score=eval_dict.get("technical_score", 0.0),
                    communication_score=eval_dict.get("communication_score", 0.0),
                    completeness_score=eval_dict.get("completeness_score", 0.0),
                    relevance_score=eval_dict.get("relevance_score", 0.0),
                    confidence_score=eval_dict.get("confidence_score", 0.0),
                    strengths=eval_dict.get("strengths"),
                    weaknesses=eval_dict.get("weaknesses"),
                    missing_concepts=eval_dict.get("missing_concepts"),
                    improvement_suggestions=eval_dict.get("improvement_suggestions"),
                    ideal_answer=eval_dict.get("ideal_answer")
                )
                db.add(fb)
            db.commit()
            return db.get(Feedback, fb.id)
        except Exception as e:
            db.rollback()
            logger.error(f"Error in evaluate_answer_ai: {e}")
            raise e
        finally:
            db.close()

    def end_session(self, session_id: int, status: str = "COMPLETED") -> Optional[InterviewSession]:
        """Finalizes the active session, computing averages and generating session report logs."""
        logger.info(f"Concluding session: {session_id} with status {status}")
        db = DatabaseManager().get_session()
        try:
            session = self.interview_repo.get_session_details(db, session_id)
            if not session:
                logger.error(f"Session ID {session_id} not found.")
                return None
                
            session.status = status
            
            # Fetch all feedback records for answers in this session
            feedbacks = (
                db.query(Feedback)
                .join(Answer)
                .join(Question)
                .filter(Question.session_id == session_id)
                .all()
            )
            
            if feedbacks:
                total_feedbacks = len(feedbacks)
                avg_tech = sum(fb.technical_score for fb in feedbacks) / total_feedbacks
                avg_comm = sum(fb.communication_score for fb in feedbacks) / total_feedbacks
                avg_comp = sum(fb.completeness_score for fb in feedbacks) / total_feedbacks
                avg_rel = sum(fb.relevance_score for fb in feedbacks) / total_feedbacks
                avg_conf = sum(fb.confidence_score for fb in feedbacks) / total_feedbacks
                avg_overall = (avg_tech + avg_comm + avg_comp + avg_rel + avg_conf) / 5.0
                
                session.overall_score = avg_overall
                
                # Prepare averages payload for synthesis
                averages = {
                    "technical_score": avg_tech,
                    "communication_score": avg_comm,
                    "completeness_score": avg_comp,
                    "relevance_score": avg_rel,
                    "confidence_score": avg_conf,
                    "overall_score": avg_overall
                }
                
                # Prepare evaluations detailed logs
                evaluations_list = []
                for fb in feedbacks:
                    evaluations_list.append({
                        "question": fb.answer.question.question_text if fb.answer and fb.answer.question else "",
                        "answer": fb.answer.response_text if fb.answer else "",
                        "scores": {
                            "technical": fb.technical_score,
                            "communication": fb.communication_score,
                            "completeness": fb.completeness_score,
                            "relevance": fb.relevance_score,
                            "confidence": fb.confidence_score,
                            "overall": fb.technical_score # default/composite
                        },
                        "strengths": fb.strengths or [],
                        "weaknesses": fb.weaknesses or []
                    })
                
                # Synthesize session feedback using LLM
                try:
                    report_dict = self.feedback_generator.compile_session_report(
                        job_title=session.job_role.title,
                        difficulty=session.difficulty,
                        interview_type=session.interview_type,
                        averages=averages,
                        evaluations=evaluations_list
                    )
                    
                    # Construct overall report feedback text
                    overall_feedback_str = (
                        f"Overall Performance Assessment:\n{report_dict.get('overall_feedback')}\n\n"
                        f"Averages:\n"
                        f"- Technical Score: {avg_tech:.1f}/10\n"
                        f"- Communication: {avg_comm:.1f}/10\n"
                        f"- Completeness: {avg_comp:.1f}/10\n"
                        f"- Relevance: {avg_rel:.1f}/10\n"
                        f"- Confidence: {avg_conf:.1f}/10\n\n"
                        f"Actionable Improvement Plan:\n{report_dict.get('improvement_suggestions')}"
                    )
                    session.overall_feedback = overall_feedback_str
                    
                    # Store performance metrics for analytics/plotting
                    db.query(PerformanceMetrics).filter(PerformanceMetrics.session_id == session_id).delete()
                    
                    for key, val in averages.items():
                        metric = PerformanceMetrics(
                            session_id=session_id,
                            section_name=key.replace("_score", "").capitalize(),
                            score=val,
                            notes=f"Average {key.replace('_', ' ')} across {total_feedbacks} rounds."
                        )
                        db.add(metric)
                except Exception as eval_err:
                    logger.error(f"Error compiling session evaluation report via LLM: {eval_err}")
                    # Fallback feedback if LLM synthesis fails
                    session.overall_feedback = (
                        f"Interview completed successfully.\n\n"
                        f"Averages:\n"
                        f"- Overall Composite Score: {avg_overall:.1f}/10\n"
                        f"- Technical: {avg_tech:.1f}/10\n"
                        f"- Communication: {avg_comm:.1f}/10\n"
                        f"- Completeness: {avg_comp:.1f}/10\n"
                        f"- Relevance: {avg_rel:.1f}/10\n"
                        f"- Confidence: {avg_conf:.1f}/10"
                    )
            else:
                session.overall_score = 0.0
                session.overall_feedback = "Interview session aborted or completed with no responses."
            
            db.commit()
            return self.interview_repo.get_session_details(db, session_id)
        except Exception as e:
            db.rollback()
            logger.error(f"Error ending interview session: {e}")
            raise e
        finally:
            db.close()
