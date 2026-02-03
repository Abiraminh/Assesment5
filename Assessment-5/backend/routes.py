from fastapi import APIRouter
from db import get_patient, save_log
from rag import pipeline

router = APIRouter()

@router.get("/ask")
def ask(name: str, question: str):
    try:
        patient = get_patient(name)

        if not patient:
            return {"error": "Patient not found"}

        # 🔹 ADD THIS BLOCK
        patient_context = f"""
Patient Details:
Name: {patient.name}
Age: {patient.age}
Condition: {patient.condition}
Insurance: {patient.insurance}
"""

        combined_question = patient_context + "\nQuestion: " + question

        
        answer,policies = pipeline(combined_question)

        save_log(name, question, answer)

        return {
            "patient": {
                "name": patient.name,
                "age": patient.age,
                "condition": patient.condition,
                "insurance": patient.insurance
            },
            "question": question,
            "answer": answer,
            "policies": policies
        }

    except Exception as e:
        return {
            "error": "Backend error",
            "details": str(e)
        }
