"""
Resume Summarizer Module
Responsibility: Synthesizes a brief, formatted summary overview of the candidate's professional resume.
Compiles candidate data into dashboard-ready formats.
"""
from typing import Dict, Any

class ResumeSummarizer:
    """Creates a brief, readable overview summary of the candidate's profile."""
    
    def __init__(self):
        pass

    def generate_summary_text(self, parsed_data: Dict[str, Any]) -> str:
        """
        Synthesizes a short, formatted text block summarizing the profile.
        Does not invoke LLM again, avoiding redundant API calls.
        """
        full_name = parsed_data.get("full_name") or "Candidate"
        email = parsed_data.get("email") or "Not provided"
        phone = parsed_data.get("phone") or "Not provided"
        domain = parsed_data.get("technical_domain") or "General"
        level = parsed_data.get("experience_level") or "Entry-Level"
        summary = parsed_data.get("resume_summary") or "No summary available."
        
        skills = parsed_data.get("skills") or []
        skills_str = ", ".join(skills[:10]) + ("..." if len(skills) > 10 else "")
        
        langs = parsed_data.get("programming_languages") or []
        langs_str = ", ".join(langs) if langs else "None listed"
        
        # Compile plain text formatting
        text = (
            f"Candidate: {full_name}\n"
            f"Contact: {email} | {phone}\n"
            f"Domain: {domain} ({level})\n\n"
            f"Professional Summary:\n{summary}\n\n"
            f"Core Skills: {skills_str}\n"
            f"Languages: {langs_str}\n"
        )
        return text

    def generate_summary_html(self, parsed_data: Dict[str, Any]) -> str:
        """Generates structured HTML formatting for UI text browser windows."""
        full_name = parsed_data.get("full_name") or "Candidate"
        email = parsed_data.get("email") or "Not provided"
        phone = parsed_data.get("phone") or "Not provided"
        domain = parsed_data.get("technical_domain") or "General"
        level = parsed_data.get("experience_level") or "Entry-Level"
        summary = parsed_data.get("resume_summary") or "No summary available."
        
        skills = parsed_data.get("skills") or []
        skills_list_html = "".join(f"<li style='margin-bottom: 2px;'>{s}</li>" for s in skills[:15])
        
        langs = parsed_data.get("programming_languages") or []
        langs_str = ", ".join(langs) if langs else "None listed"
        
        frameworks = parsed_data.get("frameworks") or []
        fw_str = ", ".join(frameworks) if frameworks else "None listed"
        
        tools = parsed_data.get("tools") or []
        tools_str = ", ".join(tools) if tools else "None listed"
        
        html = f"""
        <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4;">
            <h2 style="color: #818cf8; margin-top: 0; margin-bottom: 5px;">{full_name}</h2>
            <p style="margin-top: 0; margin-bottom: 10px; color: #94a3b8; font-size: 12px;">
                <b>Email:</b> {email} | <b>Phone:</b> {phone}
            </p>
            <p style="margin-bottom: 15px;">
                <span style="background-color: #6366f1; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-right: 5px;">{domain}</span>
                <span style="background-color: #475569; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">{level}</span>
            </p>
            <h4 style="color: #ffffff; margin-bottom: 5px; border-bottom: 1px solid #334155; padding-bottom: 3px;">Professional Summary</h4>
            <p style="margin-top: 5px; margin-bottom: 15px; font-style: italic; color: #cbd5e1;">"{summary}"</p>
            
            <h4 style="color: #ffffff; margin-bottom: 5px; border-bottom: 1px solid #334155; padding-bottom: 3px;">Technical Stack Overview</h4>
            <table style="width: 100%; margin-top: 5px; font-size: 12px;">
                <tr>
                    <td style="color: #94a3b8; width: 100px; padding: 3px 0;"><b>Languages:</b></td>
                    <td style="color: #e2e8f0; padding: 3px 0;">{langs_str}</td>
                </tr>
                <tr>
                    <td style="color: #94a3b8; padding: 3px 0;"><b>Frameworks:</b></td>
                    <td style="color: #e2e8f0; padding: 3px 0;">{fw_str}</td>
                </tr>
                <tr>
                    <td style="color: #94a3b8; padding: 3px 0;"><b>Tools:</b></td>
                    <td style="color: #e2e8f0; padding: 3px 0;">{tools_str}</td>
                </tr>
            </table>
            
            <h4 style="color: #ffffff; margin-top: 15px; margin-bottom: 5px; border-bottom: 1px solid #334155; padding-bottom: 3px;">Skills List</h4>
            <ul style="margin-top: 5px; padding-left: 20px;">
                {skills_list_html}
            </ul>
        </div>
        """
        return html
