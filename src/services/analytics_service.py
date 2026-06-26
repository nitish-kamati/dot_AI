"""
Analytics Service
Responsibility: Aggregates historical metrics across sessions to compile trend analytics and export results.
Formats PDF and JSON summaries of completed interview sessions.
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional

from database.connection import DatabaseManager
from src.models.interview import InterviewSession, Question, Answer
from src.models.feedback import Feedback
from src.repositories.interview_repository import InterviewRepository
from src.repositories.feedback_repository import FeedbackRepository

# ReportLab imports for professional PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

logger = logging.getLogger(__name__)

class AnalyticsService:
    """Calculates overall progress markers, conceptual gaps, and handles reporting functions."""
    
    def __init__(self, interview_repo: InterviewRepository, feedback_repo: FeedbackRepository):
        self.interview_repo = interview_repo
        self.feedback_repo = feedback_repo

    def get_progress_trends(self, user_id: int) -> List[Dict[str, Any]]:
        """Fetch average scores and categories sorted chronologically for chart plotting."""
        logger.info(f"Generating trend analysis for user: {user_id}")
        db = DatabaseManager().get_session()
        try:
            # Query completed sessions
            sessions = (
                db.query(InterviewSession)
                .filter(InterviewSession.user_id == user_id, InterviewSession.status == "COMPLETED")
                .order_by(InterviewSession.created_at.asc())
                .all()
            )
            
            trends = []
            for s in sessions:
                # Eager load feedback averages
                feedbacks = (
                    db.query(Feedback)
                    .join(Answer)
                    .join(Question)
                    .filter(Question.session_id == s.id)
                    .all()
                )
                
                avg_tech = sum(fb.technical_score for fb in feedbacks) / len(feedbacks) if feedbacks else 0.0
                avg_comm = sum(fb.communication_score for fb in feedbacks) / len(feedbacks) if feedbacks else 0.0
                avg_conf = sum(fb.confidence_score for fb in feedbacks) / len(feedbacks) if feedbacks else 0.0
                
                trends.append({
                    "session_id": s.id,
                    "role_title": s.job_role.title,
                    "date": s.created_at.strftime("%Y-%m-%d"),
                    "overall_score": s.overall_score or 0.0,
                    "technical_score": avg_tech,
                    "communication_score": avg_comm,
                    "confidence_score": avg_conf
                })
            return trends
        except Exception as e:
            logger.error(f"Error fetching progress trends: {e}")
            return []
        finally:
            db.close()

    def get_session_analytics(self, session_id: int) -> Dict[str, Any]:
        """Compile a breakdown of rubric dimensions (Technical, Communication, etc.) for a session."""
        logger.info(f"Compiling session metrics for session: {session_id}")
        db = DatabaseManager().get_session()
        try:
            session = self.interview_repo.get_session_details(db, session_id)
            if not session:
                return {}
                
            feedbacks = [q.answer.feedback for q in session.questions if q.answer and q.answer.feedback]
            if not feedbacks:
                return {}
                
            total_fb = len(feedbacks)
            return {
                "technical_score": sum(fb.technical_score for fb in feedbacks) / total_fb,
                "communication_score": sum(fb.communication_score for fb in feedbacks) / total_fb,
                "completeness_score": sum(fb.completeness_score for fb in feedbacks) / total_fb,
                "relevance_score": sum(fb.relevance_score for fb in feedbacks) / total_fb,
                "confidence_score": sum(fb.confidence_score for fb in feedbacks) / total_fb,
                "overall_score": session.overall_score or 0.0
            }
        except Exception as e:
            logger.error(f"Error compiling session analytics: {e}")
            return {}
        finally:
            db.close()

    def export_session_json(self, session_id: int, output_path: str) -> bool:
        """Exports raw interview history, answers, and scores to a JSON file."""
        logger.info(f"Exporting session {session_id} to JSON at {output_path}")
        db = DatabaseManager().get_session()
        try:
            session = self.interview_repo.get_session_details(db, session_id)
            if not session:
                return False
                
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            
            data = {
                "session_id": session.id,
                "role_title": session.job_role.title,
                "difficulty": session.difficulty,
                "interview_type": session.interview_type,
                "overall_score": session.overall_score or 0.0,
                "overall_feedback": session.overall_feedback or "",
                "created_at": session.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "questions": []
            }
            
            for q in session.questions:
                q_data = {
                    "question_text": q.question_text,
                    "category": q.question_category,
                    "round_number": q.round_number,
                    "answer_text": q.answer.response_text if q.answer else "",
                    "duration_sec": q.answer.response_duration_sec if q.answer else 0,
                    "scores": {}
                }
                
                if q.answer and q.answer.feedback:
                    fb = q.answer.feedback
                    q_data["scores"] = {
                        "technical": fb.technical_score,
                        "communication": fb.communication_score,
                        "completeness": fb.completeness_score,
                        "relevance": fb.relevance_score,
                        "confidence": fb.confidence_score
                    }
                    q_data["strengths"] = fb.strengths or []
                    q_data["weaknesses"] = fb.weaknesses or []
                    q_data["ideal_answer"] = fb.ideal_answer or ""
                    
                data["questions"].append(q_data)
                
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
                
            return True
        except Exception as e:
            logger.error(f"Error exporting session to JSON: {e}")
            return False
        finally:
            db.close()

    def export_session_pdf(self, session_id: int, output_path: str) -> bool:
        """Generates a professional PDF performance dashboard summarizing feedback."""
        logger.info(f"Exporting session {session_id} to PDF at {output_path}")
        db = DatabaseManager().get_session()
        try:
            session = self.interview_repo.get_session_details(db, session_id)
            if not session:
                logger.error("Session not found.")
                return False
                
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            
            doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
            story = []
            
            styles = getSampleStyleSheet()
            
            # Custom Styles
            title_style = ParagraphStyle(
                'DocTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#4f46e5'), # indigo-600
                spaceAfter=15
            )
            
            section_style = ParagraphStyle(
                'SectionHeader',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#1e293b'), # slate-800
                spaceBefore=12,
                spaceAfter=6
            )
            
            body_style = ParagraphStyle(
                'Body',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#334155'), # slate-700
                spaceAfter=8,
                leading=14
            )
            
            bold_label_style = ParagraphStyle(
                'BoldLabel',
                parent=body_style,
                fontName='Helvetica-Bold'
            )
            
            # Title
            story.append(Paragraph("Dot-AI Interview Coach - Performance Report", title_style))
            story.append(Spacer(1, 10))
            
            # 1. Candidate & Metadata Details Table
            user = session.user
            date_str = session.created_at.strftime("%Y-%m-%d %H:%M")
            meta_data = [
                [Paragraph("<b>Candidate:</b>", body_style), Paragraph(user.email if user else "Candidate", body_style),
                 Paragraph("<b>Date:</b>", body_style), Paragraph(date_str, body_style)],
                [Paragraph("<b>Job Role:</b>", body_style), Paragraph(session.job_role.title, body_style),
                 Paragraph("<b>Difficulty:</b>", body_style), Paragraph(session.difficulty, body_style)],
                [Paragraph("<b>Interview Type:</b>", body_style), Paragraph(session.interview_type, body_style),
                 Paragraph("<b>Overall Score:</b>", body_style), Paragraph(f"<b>{session.overall_score:.1f} / 10.0</b>", body_style)]
            ]
            meta_table = Table(meta_data, colWidths=[100, 170, 70, 180])
            meta_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                ('TOPPADDING', (0,0), (-1,-1), 4),
                ('LINEBELOW', (0,-1), (-1,-1), 1, colors.HexColor('#e2e8f0')),
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 15))
            
            # 2. Rubric Averages Table
            feedbacks = [q.answer.feedback for q in session.questions if q.answer and q.answer.feedback]
            if feedbacks:
                total_fb = len(feedbacks)
                avg_tech = sum(fb.technical_score for fb in feedbacks) / total_fb
                avg_comm = sum(fb.communication_score for fb in feedbacks) / total_fb
                avg_comp = sum(fb.completeness_score for fb in feedbacks) / total_fb
                avg_rel = sum(fb.relevance_score for fb in feedbacks) / total_fb
                avg_conf = sum(fb.confidence_score for fb in feedbacks) / total_fb
                
                rubric_data = [
                    [Paragraph("<b>Technical Accuracy</b>", bold_label_style),
                     Paragraph("<b>Communication</b>", bold_label_style),
                     Paragraph("<b>Completeness</b>", bold_label_style),
                     Paragraph("<b>Relevance</b>", bold_label_style),
                     Paragraph("<b>Confidence</b>", bold_label_style)],
                    [f"{avg_tech:.1f}/10", f"{avg_comm:.1f}/10", f"{avg_comp:.1f}/10", f"{avg_rel:.1f}/10", f"{avg_conf:.1f}/10"]
                ]
                rubric_table = Table(rubric_data, colWidths=[108]*5)
                rubric_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('TOPPADDING', (0,0), (-1,-1), 6),
                ]))
                story.append(Paragraph("Dimension Performance Breakdown", section_style))
                story.append(rubric_table)
                story.append(Spacer(1, 15))
                
            # 3. Overall Feedback text
            story.append(Paragraph("Overall Coaching Summary & Roadmap", section_style))
            fb_text = session.overall_feedback or "N/A"
            story.append(Paragraph(fb_text.replace("\n", "<br/>"), body_style))
            story.append(Spacer(1, 15))
            
            # 4. Question by Question details
            story.append(Paragraph("Question & Answer Details", section_style))
            for idx, q in enumerate(session.questions, 1):
                ans = q.answer
                fb = ans.feedback if ans else None
                
                story.append(Paragraph(f"<b>Question {idx}:</b> {q.question_text}", body_style))
                story.append(Paragraph(f"<b>Candidate Answer:</b> <i>\"{ans.response_text if ans else 'No response.'}\"</i>", body_style))
                
                if fb:
                    q_scores = f"Score: <b>{fb.technical_score:.1f}/10</b> &nbsp;|&nbsp; Technical: {fb.technical_score:.1f} &nbsp;|&nbsp; Communication: {fb.communication_score:.1f} &nbsp;|&nbsp; Completeness: {fb.completeness_score:.1f}"
                    story.append(Paragraph(q_scores, body_style))
                    
                    if fb.strengths:
                        story.append(Paragraph("<b>Strengths:</b> " + ", ".join(fb.strengths), body_style))
                    if fb.weaknesses:
                        story.append(Paragraph("<b>Weaknesses:</b> " + ", ".join(fb.weaknesses), body_style))
                    if fb.ideal_answer:
                        story.append(Paragraph(f"<b>Ideal Answer:</b> {fb.ideal_answer}", body_style))
                        
                story.append(Spacer(1, 10))
                
            doc.build(story)
            logger.info("PDF generated successfully.")
            return True
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            return False
        finally:
            db.close()
