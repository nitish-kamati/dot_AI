"""
Application Bootstrap Entry Point
Responsibility: Application startup manager initializing global configs,
database engines schema tables, default job roles seeds, controller signal bindings,
and launching the PyQt6 graphical event loop.
"""
import sys
import os

# Add project root directory to sys.path to enable imports of config and database
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from PyQt6.QtWidgets import QApplication, QMessageBox, QFileDialog
from PyQt6.QtCore import QTimer
from config.logging_config import setup_logging
from database.connection import DatabaseManager
from src.utils.config_manager import ConfigManager
from src.utils.session_manager import SessionState
from src.gui.main_window import MainWindow

# Core Services
from src.services.auth_service import AuthService
from src.services.resume_service import ResumeService
from src.services.interview_service import InterviewService
from src.services.analytics_service import AnalyticsService

# Repositories
from src.repositories.user_repository import UserRepository
from src.repositories.resume_repository import ResumeRepository
from src.repositories.interview_repository import InterviewRepository
from src.repositories.feedback_repository import FeedbackRepository

# Controllers
from src.gui.controllers.auth_controller import AuthController
from src.gui.controllers.resume_controller import ResumeController
from src.gui.controllers.interview_controller import InterviewController, TranscriptionWorker
from src.gui.controllers.settings_controller import SettingsController
from src.gui.controllers.analytics_controller import AnalyticsController

# Models
from src.models.interview import JobRole, InterviewSession
from src.models.user import User
from src.ai.summarizer import ResumeSummarizer
from src.speech.recorder import AudioRecorder

logger = logging.getLogger("main")

def seed_job_roles(db_manager: DatabaseManager) -> None:
    """Pre-populates the database with default Job Roles in SQLite."""
    session = db_manager.get_session()
    
    default_roles = [
        ("Software Engineer", "General software construction and lifecycle design."),
        ("Python Developer", "Python coding, scripting, and web integrations."),
        ("Java Developer", "Enterprise applications design using Java, Spring, and SQL."),
        ("Backend Developer", "Server side engineering, API creation, and database modeling."),
        ("Frontend Developer", "Responsive Web interfaces, HTML, CSS, and Javascript UI."),
        ("Full Stack Developer", "Cross tier frontend interfaces and backend database services."),
        ("AI Engineer", "LLM integrations, prompt tuning, and cognitive reasoning pipelines."),
        ("Machine Learning Engineer", "Training, optimizing, and deploying deep neural networks."),
        ("Data Analyst", "Data visualization, statistical plotting, and reporting insights."),
        ("Cyber Security Analyst", "Security monitoring, threat testing, and system integrity enforcement.")
    ]
    
    try:
        # Check if table already contains seeded elements to avoid duplicates
        existing_count = session.query(JobRole).count()
        if existing_count == 0:
            logger.info("Seeding default job roles lookup database...")
            for title, desc in default_roles:
                new_role = JobRole(title=title, base_description=desc, required_skills=[])
                session.add(new_role)
            session.commit()
            logger.info("Successfully seeded default job roles.")
        else:
            logger.info(f"Database already seeded with {existing_count} job roles.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error seeding job roles lookup database: {e}")
    finally:
        session.close()

def seed_demo_user(db_manager: DatabaseManager, auth_service: AuthService) -> None:
    """Pre-populates database with a demo account and sample completed session for demonstration."""
    session = db_manager.get_session()
    try:
        # Check if demo user already exists
        existing_user = session.query(User).filter(User.email == "demo@dotai.com").first()
        if not existing_user:
            logger.info("Seeding default demo account 'demo@dotai.com'...")
            # 1. Register user
            user = auth_service.register_user("demo@dotai.com", "Password123", "Password123")
            if not user:
                logger.error("Failed to register demo user.")
                return
                
            # 2. Add sample resume data
            resume = Resume(
                user_id=user.id,
                filename="sample_resume.docx",
                file_path="storage/resumes/sample_resume.docx"
            )
            session.add(resume)
            session.flush()
            
            from src.models.resume import ParsedResumeData
            parsed = ParsedResumeData(
                resume_id=resume.id,
                full_name="John Demo",
                email="demo@dotai.com",
                phone="555-0199",
                skills=["Python", "SQLAlchemy", "PyQt6", "SQLite", "Matplotlib", "ReportLab"],
                programming_languages=["Python", "SQL", "C++"],
                frameworks=["PyQt6", "SQLAlchemy", "Flask"],
                tools=["Git", "Docker", "VS Code"],
                education=["B.S. Computer Science, University of Technology"],
                experience=["Software Engineer at TechCorp (2 years)"],
                certifications=["AWS Certified Developer"],
                projects=["Dot-AI Interview Coach app"],
                achievements=["Best Innovation Award 2026"],
                strong_skills=["Python OOP", "GUI Layouts Design", "Relational Database SQL"],
                weak_areas=["Cloud Deployments", "Containerization Security"],
                missing_skills=["Kubernetes", "Redis"],
                resume_summary="Experienced Python developer specializing in desktop applications and database interfaces.",
                candidate_profile="Software Engineer with strong fundamentals in Python, PyQt6, and relational databases.",
                technical_domain="Backend & Desktop Engineering",
                experience_level="Mid-Level"
            )
            session.add(parsed)
            session.flush()
            
            # 3. Add sample completed interview session
            role = session.query(JobRole).first()
            role_id = role.id if role else 1
            
            sample_session = InterviewSession(
                user_id=user.id,
                resume_id=resume.id,
                job_role_id=role_id,
                difficulty="MEDIUM",
                interview_type="TECHNICAL",
                total_questions=3,
                status="COMPLETED",
                overall_score=8.2,
                overall_feedback="Demonstrated strong conceptual grasp of python desktop programming. Communication was highly clear and structured, though some details about SQLite WAL connection modes could have been deeper.",
                voice_mode=False,
                time_limit_sec=60
            )
            session.add(sample_session)
            session.flush()
            
            # 4. Add questions, answers, and feedbacks
            q1 = Question(session_id=sample_session.id, question_text="Explain the difference between thread processes and event loops in PyQt6.", question_category="TECHNICAL", round_number=1)
            q2 = Question(session_id=sample_session.id, question_text="How does SQLAlchemy manage connection transactions in scoped sessions?", question_category="TECHNICAL", round_number=2)
            q3 = Question(session_id=sample_session.id, question_text="What are SQLite write-ahead logging (WAL) modes and why are they useful?", question_category="TECHNICAL", round_number=3)
            session.add(q1)
            session.add(q2)
            session.add(q3)
            session.flush()
            
            a1 = Answer(question_id=q1.id, response_text="In PyQt6, the main thread runs the QEventLoop to process GUI paint events and user clicks. If a long task is run on this thread, it freezes the UI. We use QThread to run tasks in the background and communicate with the main thread via signals and slots.", response_duration_sec=32)
            a2 = Answer(question_id=q2.id, response_text="SQLAlchemy uses a Session to wrap transactions. A scoped session ensures that each thread gets a thread-local session, which is safe for concurrent access in multi-threaded desktop environments like PyQt.", response_duration_sec=45)
            a3 = Answer(question_id=q3.id, response_text="WAL mode allows multiple concurrent readers while writing to a separate log file, which avoids connection locking issues and improves performance in SQLite.", response_duration_sec=25)
            session.add(a1)
            session.add(a2)
            session.add(a3)
            session.flush()
            
            from src.models.feedback import Feedback
            f1 = Feedback(
                answer_id=a1.id,
                technical_score=8.5,
                communication_score=9.0,
                completeness_score=8.0,
                relevance_score=9.0,
                confidence_score=8.5,
                strengths=["Accurate explanation of QEventLoop", "Used signals/slots terms correctly"],
                weaknesses=["Did not mention QThreadPool or QRunnable"],
                ideal_answer="GUI threads handle events; background threads do CPU work using QThread.",
                improvement_suggestions="Mention task queues."
            )
            f2 = Feedback(
                answer_id=a2.id,
                technical_score=8.0,
                communication_score=8.5,
                completeness_score=8.0,
                relevance_score=8.5,
                confidence_score=8.0,
                strengths=["Good understanding of scoped sessions"],
                weaknesses=["Missed connection release details"],
                ideal_answer="Scoped sessions yield thread-local session objects.",
                improvement_suggestions="Discuss scoped_session.remove()."
            )
            f3 = Feedback(
                answer_id=a3.id,
                technical_score=8.0,
                communication_score=8.0,
                completeness_score=8.0,
                relevance_score=8.5,
                confidence_score=8.0,
                strengths=["Correctly explained concurrent read/write benefits"],
                weaknesses=["Did not list file system changes like .wal files"],
                ideal_answer="WAL mode keeps writes in a wal file for concurrency.",
                improvement_suggestions="Discuss file system impact."
            )
            session.add(f1)
            session.add(f2)
            session.add(f3)
            
            session.commit()
            logger.info("Successfully seeded demo account and session data.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error seeding demo account database: {e}")
    finally:
        session.close()

def on_login_success(user_id: int, main_win: MainWindow, resume_service: ResumeService, analytics_service: AnalyticsService, db_manager: DatabaseManager) -> None:
    """Loads user profile and resume data, populating views before redirecting to dashboard."""
    db = db_manager.get_session()
    try:
        user = db.get(User, user_id)
        if not user:
            logger.error(f"User ID {user_id} not found in DB during dashboard load.")
            return
            
        email = user.email
        
        # 1. Update dashboard welcome
        main_win.dashboard_view.set_user_details(email)
        
        # 2. Fetch seeded Job Roles and populate combo boxes
        roles = db.query(JobRole).all()
        roles_list = [(r.id, r.title) for r in roles]
        main_win.dashboard_view.populate_roles(roles_list)
        main_win.interview_config_view.populate_roles(roles_list)
        
        # 3. Fetch trends & populate dashboard stats / recent sessions
        trends = analytics_service.get_progress_trends(user_id)
        total = len(trends)
        best = max([t["overall_score"] for t in trends]) if trends else 0.0
        avg = sum([t["overall_score"] for t in trends]) / total if total > 0 else 0.0
        main_win.dashboard_view.update_stats(total, best, avg)
        main_win.dashboard_view.update_recent_sessions(trends)
        
        # 4. Check for uploaded resumes
        resumes = resume_service.get_resumes_by_user(user_id)
        if resumes:
            # Load last uploaded resume
            last_resume = sorted(resumes, key=lambda r: r.upload_timestamp)[-1]
            SessionState().active_resume_id = last_resume.id
            
            # Fetch parsed data
            parsed_data = resume_service.get_parsed_data(last_resume.id)
            if parsed_data:
                summarizer = ResumeSummarizer()
                data_dict = {
                    "full_name": parsed_data.full_name,
                    "email": parsed_data.email,
                    "phone": parsed_data.phone,
                    "skills": parsed_data.skills,
                    "programming_languages": parsed_data.programming_languages,
                    "frameworks": parsed_data.frameworks,
                    "tools": parsed_data.tools,
                    "education": parsed_data.education,
                    "experience": parsed_data.experience,
                    "certifications": parsed_data.certifications,
                    "projects": parsed_data.projects,
                    "achievements": parsed_data.achievements,
                    "strong_skills": parsed_data.strong_skills,
                    "weak_areas": parsed_data.weak_areas,
                    "missing_skills": parsed_data.missing_skills,
                    "resume_summary": parsed_data.resume_summary,
                    "candidate_profile": parsed_data.candidate_profile,
                    "technical_domain": parsed_data.technical_domain,
                    "experience_level": parsed_data.experience_level
                }
                
                summary_html = summarizer.generate_summary_html(data_dict)
                upload_date_str = last_resume.upload_timestamp.strftime("%Y-%m-%d %H:%M")
                
                # Render skills mastery layout
                skills_html = f"""
                <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4;">
                    <h4 style="color: #22c55e; margin-bottom: 5px; margin-top: 0px;">Conceptual Strengths</h4>
                    <ul style="padding-left: 20px; margin-top: 5px; margin-bottom: 10px;">
                        {"".join(f"<li>{s}</li>" for s in (parsed_data.strong_skills or [])) if parsed_data.strong_skills else "<li>None highlight.</li>"}
                    </ul>
                    
                    <h4 style="color: #ef4444; margin-bottom: 5px; margin-top: 15px;">AI-Detected Gaps</h4>
                    <ul style="padding-left: 20px; margin-top: 5px; margin-bottom: 10px;">
                        {"".join(f"<li>{w}</li>" for w in (parsed_data.weak_areas or [])) if parsed_data.weak_areas else "<li>None highlight.</li>"}
                    </ul>
                </div>
                """
                
                main_win.dashboard_view.show_resume_profile(
                    last_resume.filename,
                    upload_date_str,
                    summary_html,
                    skills_html
                )
                
                # Load structural analysis pages
                insights_html = f"""
                <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4;">
                    <h3 style="color: #22c55e; margin-bottom: 5px;">Conceptual Strengths</h3>
                    <ul style="padding-left: 20px; margin-top: 5px;">
                        {"".join(f"<li>{s}</li>" for s in (parsed_data.strong_skills or []))}
                    </ul>
                    
                    <h3 style="color: #ef4444; margin-bottom: 5px; margin-top: 15px;">AI-Detected Gaps</h3>
                    <ul style="padding-left: 20px; margin-top: 5px;">
                        {"".join(f"<li>{w}</li>" for w in (parsed_data.weak_areas or []))}
                    </ul>
                    
                    <h3 style="color: #eab308; margin-bottom: 5px; margin-top: 15px;">Target Missing Skills</h3>
                    <ul style="padding-left: 20px; margin-top: 5px;">
                        {"".join(f"<li>{m}</li>" for m in (parsed_data.missing_skills or []))}
                    </ul>
                    
                    <h3 style="color: #818cf8; margin-bottom: 5px; margin-top: 15px;">Candidate Context Profile</h3>
                    <p style="font-style: italic; color: #cbd5e1; margin-top: 5px;">
                        "{parsed_data.candidate_profile or 'No details available.'}"
                    </p>
                </div>
                """
                main_win.resume_analysis_view.display_parsed_profile(summary_html, insights_html)
            else:
                main_win.dashboard_view.show_empty_profile()
        else:
            main_win.dashboard_view.show_empty_profile()
            
        main_win.show_dashboard()
    except Exception as e:
        logger.error(f"Error loading dashboard user assets: {e}")
    finally:
        db.close()

def on_parse_completed(success: bool, message: str, main_win: MainWindow, resume_service: ResumeService, analytics_service: AnalyticsService, db_manager: DatabaseManager) -> None:
    """Updates dashboard and displays analysis view upon successful background parsing."""
    main_win.resume_upload_view.show_parsing_status(False, message)
    if success:
        user_id = SessionState().current_user_id
        if user_id:
            on_login_success(user_id, main_win, resume_service, analytics_service, db_manager)
            main_win.show_resume_analysis()
    else:
        main_win.resume_upload_view.status_label.setText(f"Error: {message}")

def on_logout(main_win: MainWindow) -> None:
    """Clears global session values and returns window to login stack."""
    SessionState().clear()
    main_win.login_view.email_input.clear()
    main_win.login_view.password_input.clear()
    main_win.login_view.confirm_password_input.clear()
    main_win.login_view.status_label.setText("")
    main_win.show_login()

def setup_interview_routing(
    main_win: MainWindow, interview_service: InterviewService,
    interview_controller: InterviewController, db_manager: DatabaseManager,
    auth_service: AuthService
):
    """Wires signals and handlers for the mock interview round cycles, voice recording STT, and results."""
    # Track active round state locally
    state = {
        "current_question_id": None,
        "total_questions": 5,
        "current_round": 0,
        "question_start_time": None
    }

    # Audio recorder state
    audio_recorder = AudioRecorder()
    transcription_worker = [None]

    def on_start_session(config_data: dict):
        user_id = SessionState().current_user_id
        resume_id = SessionState().active_resume_id
        if not user_id or not resume_id:
            logger.error("Missing user_id or active resume_id. Cannot start interview session.")
            main_win.show_dashboard()
            return
            
        try:
            session = interview_service.start_session(
                user_id=user_id,
                resume_id=resume_id,
                job_role_id=config_data["role_id"],
                difficulty=config_data["difficulty"],
                interview_type=config_data["interview_type"],
                total_questions=config_data["total_questions"],
                voice_mode=config_data["voice_mode"],
                time_limit_sec=config_data["time_limit"]
            )
            if session:
                SessionState().active_session_id = session.id
                state["total_questions"] = session.total_questions
                state["current_round"] = 1
                state["current_question_id"] = None
                
                # Apply config and transition
                main_win.interview_screen.set_config(session.voice_mode, session.time_limit_sec)
                main_win.show_interview_screen()
                
                # Generate first question
                interview_controller.trigger_next_question(session.id)
            else:
                logger.error("Failed to initialize session.")
        except Exception as e:
            logger.error(f"Error starting interview: {e}")

    def on_question_ready(success: bool, q_id: int, question_text: str, category: str, round_num: int):
        main_win.interview_screen.show_loading("")
        if success:
            state["current_question_id"] = q_id
            state["current_round"] = round_num
            
            import time
            state["question_start_time"] = time.time()
            
            session_id = SessionState().active_session_id
            db = db_manager.get_session()
            session = db.get(InterviewSession, session_id)
            difficulty = session.difficulty if session else "MEDIUM"
            db.close()
            
            main_win.interview_screen.display_question(
                text=question_text,
                round_num=round_num,
                total_rounds=state["total_questions"],
                category=category,
                difficulty=difficulty
            )
        else:
            logger.error(f"Question generation failed: {question_text}")
            main_win.interview_screen.display_question(
                text=f"System Error: Question generation failed.\nDetails: {question_text}",
                round_num=state["current_round"],
                total_rounds=state["total_questions"],
                category="ERROR",
                difficulty="ERROR"
            )

    def on_submit_answer(answer_text: str):
        q_id = state["current_question_id"]
        if q_id:
            import time
            duration = 0
            if state["question_start_time"]:
                duration = int(time.time() - state["question_start_time"])
            interview_controller.submit_user_response(q_id, answer_text, duration)

    def on_skip_question():
        q_id = state["current_question_id"]
        if q_id:
            import time
            duration = 0
            if state["question_start_time"]:
                duration = int(time.time() - state["question_start_time"])
            interview_controller.submit_user_response(q_id, "Skipped", duration)

    def on_eval_ready(success: bool, feedback_html: str):
        main_win.interview_screen.show_loading("")
        is_last = (state["current_round"] >= state["total_questions"])
        main_win.interview_screen.display_evaluation_feedback(feedback_html, is_last)

    def on_next_question_clicked():
        session_id = SessionState().active_session_id
        if session_id:
            if state["current_round"] >= state["total_questions"]:
                interview_controller.conclude_session(session_id)
            else:
                interview_controller.trigger_next_question(session_id)

    def on_finish_interview_clicked():
        session_id = SessionState().active_session_id
        if session_id:
            interview_controller.conclude_session(session_id)

    def on_session_ended(success: bool, results_dict: dict):
        main_win.interview_screen.show_loading("")
        if success:
            main_win.interview_result_view.display_results(
                role_title=results_dict.get("role_title"),
                difficulty=results_dict.get("difficulty"),
                interview_type=results_dict.get("interview_type"),
                overall_score=results_dict.get("overall_score"),
                overall_feedback=results_dict.get("overall_feedback"),
                questions_details=results_dict.get("questions_details", [])
            )
            main_win.show_interview_result()
        else:
            logger.error("Session conclusion completely failed.")
            main_win.show_dashboard()

    # Voice Mode Wires
    def on_start_recording(path: str):
        try:
            audio_recorder.start_recording(path)
        except OSError as e:
            QMessageBox.critical(main_win, "Microphone Access Failed", str(e))
            main_win.interview_screen.start_rec_btn.show()
            main_win.interview_screen.stop_rec_btn.hide()
            main_win.interview_screen.cancel_rec_btn.hide()
            main_win.interview_screen.audio_recorder_widget.hide()
            main_win.interview_screen.audio_recorder_widget.stop_widget()

    def on_stop_recording():
        path = audio_recorder.stop_recording()
        if not path:
            return
            
        main_win.interview_screen.show_loading("Transcribing audio response via local Whisper...")
        
        user_id = SessionState().current_user_id
        model_size = "base"
        if user_id:
            try:
                settings = auth_service.get_settings(user_id)
                if settings:
                    model_size = settings.whisper_model_size or "base"
            except Exception as e:
                logger.error(f"Error fetching whisper model size settings: {e}")
                
        transcription_worker[0] = TranscriptionWorker(path, model_size)
        transcription_worker[0].finished.connect(on_transcription_finished)
        transcription_worker[0].start()

    def on_cancel_recording():
        audio_recorder.cancel_recording()
        main_win.interview_screen.show_loading("")

    def on_transcription_finished(success: bool, text: str):
        main_win.interview_screen.show_loading("")
        if success:
            main_win.interview_screen.answer_text_input.setPlainText(text)
        else:
            QMessageBox.warning(main_win, "Transcription Failed", f"Whisper transcribing error: {text}")

    # Connect UI views triggers
    main_win.interview_config_view.start_session.connect(on_start_session)
    main_win.interview_screen.submit_response.connect(on_submit_answer)
    main_win.interview_screen.skip_question.connect(on_skip_question)
    main_win.interview_screen.next_question.connect(on_next_question_clicked)
    main_win.interview_screen.finish_interview.connect(on_finish_interview_clicked)
    
    # Connect Voice recording signals
    main_win.interview_screen.start_recording_requested.connect(on_start_recording)
    main_win.interview_screen.stop_recording_requested.connect(on_stop_recording)
    main_win.interview_screen.cancel_recording_requested.connect(on_cancel_recording)
    
    # Connect active background QThread events
    interview_controller.loading_started.connect(main_win.interview_screen.show_loading)
    interview_controller.question_ready.connect(on_question_ready)
    interview_controller.eval_ready.connect(on_eval_ready)
    interview_controller.session_ended.connect(on_session_ended)
    
    # Results View options wires
    main_win.interview_result_view.dashboard_clicked.connect(main_win.show_dashboard)
    main_win.interview_result_view.start_new_clicked.connect(main_win.show_interview_config)

def main():
    # 1. Initialize Logging
    setup_logging()
    logger.info("Starting Dot-AI Interview Coach application boot loader...")

    # 2. Load Configuration Manager
    ConfigManager("config/settings.yaml")

    # 3. Setup Database engine and tables
    db_manager = DatabaseManager()
    db_manager.init_db()
    
    # 4. Seed Database values
    seed_job_roles(db_manager)

    # 5. Instantiate repositories
    user_repo = UserRepository()
    resume_repo = ResumeRepository()
    interview_repo = InterviewRepository()
    feedback_repo = FeedbackRepository()

    # 6. Instantiate core services
    auth_service = AuthService(user_repo)
    seed_demo_user(db_manager, auth_service)
    resume_service = ResumeService(resume_repo)
    interview_service = InterviewService(interview_repo, feedback_repo)
    analytics_service = AnalyticsService(interview_repo, feedback_repo)

    # 7. Setup UI Controllers
    auth_controller = AuthController(auth_service)
    resume_controller = ResumeController(resume_service)
    interview_controller = InterviewController(interview_service)
    settings_controller = SettingsController(auth_service)
    analytics_controller = AnalyticsController(analytics_service)

    # 8. Start PyQt GUI Application
    app = QApplication(sys.argv)
    
    # Instantiate Main GUI stacked window containing views
    main_win = MainWindow()
    
    # Wire interview configurations
    setup_interview_routing(main_win, interview_service, interview_controller, db_manager, auth_service)
    
    # --- Connect View Signals to Controller Actions ---
    main_win.splash_screen.initialization_complete.connect(main_win.show_login)
    
    # Credentials Auth routing wires
    main_win.login_view.login_requested.connect(auth_controller.handle_login)
    main_win.login_view.register_requested.connect(auth_controller.handle_register)
    
    # Bind Controller Feedback slots
    auth_controller.login_success.connect(
        lambda uid: on_login_success(uid, main_win, resume_service, analytics_service, db_manager)
    )
    auth_controller.login_failed.connect(main_win.login_view.show_error)
    auth_controller.register_success.connect(main_win.login_view.show_success)
    auth_controller.register_failed.connect(main_win.login_view.show_error)
    
    # Ingestion Upload routing wires
    main_win.resume_upload_view.file_selected.connect(
        lambda path: resume_controller.start_parse_resume(SessionState().current_user_id, path)
    )
    resume_controller.parse_started.connect(
        lambda: main_win.resume_upload_view.show_parsing_status(True)
    )
    resume_controller.parse_completed.connect(
        lambda success, msg: on_parse_completed(success, msg, main_win, resume_service, analytics_service, db_manager)
    )

    # Navigation wires
    main_win.dashboard_view.upload_clicked.connect(main_win.show_resume_upload)
    main_win.dashboard_view.start_interview_clicked.connect(main_win.show_interview_config)
    main_win.dashboard_view.logout_clicked.connect(lambda: on_logout(main_win))
    
    # Settings Wires
    def on_settings_nav_clicked():
        user_id = SessionState().current_user_id
        if user_id:
            settings_controller.load_user_settings(user_id)
            main_win.show_settings()
    main_win.dashboard_view.settings_clicked.connect(on_settings_nav_clicked)
    
    main_win.settings_view.save_settings.connect(
        lambda settings_dict: settings_controller.save_user_settings(SessionState().current_user_id, settings_dict)
    )
    settings_controller.settings_loaded.connect(main_win.settings_view.load_settings)
    settings_controller.settings_saved.connect(
        lambda success, msg: main_win.settings_view.show_success(msg) if success else main_win.settings_view.show_success(f"Error: {msg}")
    )

    # Analytics View Loading Wires
    def on_view_analytics_clicked():
        user_id = SessionState().current_user_id
        if not user_id:
            return
            
        trends = analytics_service.get_progress_trends(user_id)
        if trends:
            total = len(trends)
            avg_overall = sum([t["overall_score"] for t in trends]) / total
            avg_tech = sum([t["technical_score"] for t in trends]) / total
            avg_comm = sum([t["communication_score"] for t in trends]) / total
            avg_conf = sum([t["confidence_score"] for t in trends]) / total
            
            feedback_html = f"""
            <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4; padding: 5px;">
                <h3 style="color: #6366f1; margin-top: 0; margin-bottom: 15px;">Overall Performance Review</h3>
                <p>You have completed <b>{total}</b> mock interview sessions.</p>
                <table width="100%" cellpadding="6" style="background-color: #0f172a; border-radius: 6px; border: 1px solid #334155; margin-bottom: 15px;">
                    <tr><td><b>Average Overall:</b></td><td align="right"><b style="color: #10b981;">{avg_overall:.1f} / 10.0</b></td></tr>
                    <tr><td><b>Average Technical:</b></td><td align="right"><b style="color: #818cf8;">{avg_tech:.1f} / 10.0</b></td></tr>
                    <tr><td><b>Average Comm.:</b></td><td align="right"><b style="color: #818cf8;">{avg_comm:.1f} / 10.0</b></td></tr>
                    <tr><td><b>Average Confidence:</b></td><td align="right"><b style="color: #818cf8;">{avg_conf:.1f} / 10.0</b></td></tr>
                </table>
                <p style="color: #cbd5e1; font-size: 13px;">Use the trends charts on the left to track your category improvements across individual practice sessions.</p>
            </div>
            """
        else:
            feedback_html = """
            <div style="font-family: 'Segoe UI', Arial; color: #94a3b8; text-align: center; padding: 30px;">
                <p>No completed interviews recorded yet.</p>
                <p style="font-size: 12px;">Start a mock session to begin generating trends and performance analytics.</p>
            </div>
            """
            
        main_win.analytics_view.load_session_analytics(feedback_html, trends)
        main_win.show_analytics()
        
    main_win.dashboard_view.view_analytics_clicked.connect(on_view_analytics_clicked)

    # Past sessions report view/export wires
    def on_view_report(session_id: int):
        interview_controller.conclude_session(session_id)
        
    def on_export_pdf_dashboard(session_id: int):
        path, _ = QFileDialog.getSaveFileName(
            main_win, "Save PDF Report",
            f"storage/reports/interview_report_{session_id}.pdf",
            "PDF Files (*.pdf)"
        )
        if path:
            analytics_controller.export_report(session_id, "pdf", path)
            
    main_win.dashboard_view.view_report_clicked.connect(on_view_report)
    main_win.dashboard_view.export_pdf_clicked.connect(on_export_pdf_dashboard)

    # Analytics page export wires
    def on_export_pdf_analytics():
        user_id = SessionState().current_user_id
        if not user_id:
            return
            
        db = db_manager.get_session()
        last_session = db.query(InterviewSession).filter(InterviewSession.user_id == user_id, InterviewSession.status == "COMPLETED").order_by(InterviewSession.created_at.desc()).first()
        session_id = last_session.id if last_session else None
        db.close()
        
        if not session_id:
            main_win.analytics_view.show_export_result(False, "No completed interview sessions found to export.")
            return
            
        path, _ = QFileDialog.getSaveFileName(
            main_win, "Save PDF Report",
            f"storage/reports/interview_report_{session_id}.pdf",
            "PDF Files (*.pdf)"
        )
        if path:
            analytics_controller.export_report(session_id, "pdf", path)
            
    def on_export_json_analytics():
        user_id = SessionState().current_user_id
        if not user_id:
            return
            
        db = db_manager.get_session()
        last_session = db.query(InterviewSession).filter(InterviewSession.user_id == user_id, InterviewSession.status == "COMPLETED").order_by(InterviewSession.created_at.desc()).first()
        session_id = last_session.id if last_session else None
        db.close()
        
        if not session_id:
            main_win.analytics_view.show_export_result(False, "No completed interview sessions found to export.")
            return
            
        path, _ = QFileDialog.getSaveFileName(
            main_win, "Save JSON Data",
            f"storage/reports/interview_report_{session_id}.json",
            "JSON Files (*.json)"
        )
        if path:
            analytics_controller.export_report(session_id, "json", path)
            
    main_win.analytics_view.export_pdf_clicked.connect(on_export_pdf_analytics)
    main_win.analytics_view.export_json_clicked.connect(on_export_json_analytics)
    
    def on_export_finished(success: bool, message: str):
        main_win.analytics_view.show_export_result(success, message)
        if success:
            QMessageBox.information(main_win, "Export Successful", message)
        else:
            QMessageBox.critical(main_win, "Export Failed", message)
            
    analytics_controller.export_completed.connect(on_export_finished)

    # Quick Start interview wire
    def on_quick_start():
        user_id = SessionState().current_user_id
        resume_id = SessionState().active_resume_id
        if not user_id or not resume_id:
            QMessageBox.warning(main_win, "Quick Start Failed", "Please upload a resume before starting an interview.")
            return
            
        settings = auth_service.get_settings(user_id)
        if not settings:
            difficulty = "MEDIUM"
            interview_type = "TECHNICAL"
            question_count = 5
        else:
            difficulty = settings.default_difficulty or "MEDIUM"
            interview_type = settings.default_interview_mode or "TECHNICAL"
            question_count = settings.default_question_count or 5
            
        role_id = main_win.dashboard_view.role_select.currentData()
        if not role_id:
            db = db_manager.get_session()
            first_role = db.query(JobRole).first()
            role_id = first_role.id if first_role else 1
            db.close()
            
        config_data = {
            "role_id": role_id,
            "difficulty": difficulty,
            "interview_type": interview_type,
            "total_questions": question_count,
            "voice_mode": False,
            "time_limit": 60
        }
        main_win.interview_config_view.start_session.emit(config_data)
        
    main_win.dashboard_view.quick_start_clicked.connect(on_quick_start)

    # Back button routing
    main_win.resume_upload_view.back_clicked.connect(main_win.show_dashboard)
    main_win.resume_analysis_view.back_clicked.connect(main_win.show_dashboard)
    main_win.resume_analysis_view.start_interview_clicked.connect(main_win.show_interview_config)
    main_win.interview_config_view.back_clicked.connect(main_win.show_dashboard)
    main_win.interview_screen.quit_session.connect(main_win.show_dashboard)
    main_win.analytics_view.back_clicked.connect(main_win.show_dashboard)
    main_win.settings_view.back_clicked.connect(main_win.show_dashboard)

    # Show window
    main_win.show()

    # Simple splash simulation progression
    timer = QTimer()
    progress = [10]
    
    def simulate_splash():
        progress[0] += 30
        main_win.splash_screen.update_progress(
            progress[0], 
            f"Initializing local configurations... {progress[0]}%"
        )
        if progress[0] >= 100:
            timer.stop()
            
    timer.timeout.connect(simulate_splash)
    timer.start(300)  # Progress updates

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
