"""
Base Model Tests
Responsibility: Verifies basic database model schema structures and ORM queries.
"""
from src.models.interview import JobRole

def test_job_role_schema_creation(test_db):
    """Verifies JobRole model can be instantiated and queried in SQLite database session."""
    # 1. Create a dummy JobRole
    new_role = JobRole(
        title="Test Developer",
        department="Quality Assurance",
        base_description="Tests software components and runs pytest suites.",
        required_skills=["Python", "Pytest"]
    )
    
    test_db.add(new_role)
    test_db.commit()
    
    # 2. Query it
    queried_role = test_db.query(JobRole).filter(JobRole.title == "Test Developer").first()
    
    assert queried_role is not None
    assert queried_role.id is not None
    assert queried_role.department == "Quality Assurance"
    assert "Pytest" in queried_role.required_skills
