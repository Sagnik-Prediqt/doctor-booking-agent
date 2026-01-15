from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

# -------------------------
# LLM (LANGUAGE ONLY)
# -------------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.3
)

def speak(instruction: str) -> str:
    """
    LLM is ONLY allowed to rephrase instructions.
    It must NEVER invent new steps or options.
    """
    return llm.invoke([
        SystemMessage(
            content=(
                "You ONLY rephrase the instruction politely and clearly. "
                "DO NOT add new steps, options, or questions."
            )
        ),
        HumanMessage(content=instruction)
    ]).content


def booking_agent(state: dict) -> dict:
    """
    STRICT FSM BOOKING AGENT (PRODUCTION SAFE)

    - Deterministic logic
    - LLM only for wording
    - One input = one stage
    - Info + booking supported together
    """

    # -------------------------
    # DOCTOR DATABASE
    # -------------------------
    doctors = {
        "cardiologist": [
            "Dr. Amit Sharma – City Health Clinic",
            "Dr. Rakesh Gupta – Heart Care Hospital",
            "Dr. Souvik Koley – Health World Hospital",
            "Dr. Mahesh Biswas – IQ City Hospital"
        ],
        "dentist": [
            "Dr. Neha Verma – Smile Dental Care",
            "Dr. Rohit Mehta – Bright Teeth Clinic",
            "Dr. Hardik Gupta – Smile Clinic",
            "Dr. Avhradeep Mallick – Dental Care"
        ],
        "dermatologist": [
            "Dr. Pooja Singh – SkinCare Clinic",
            "Dr. Anjali Sen – Derma Plus",
            "Dr. Ayush Barman – Dermato Care",
            "Dr. Avishake Sharma – Skin Cura Plus"
        ],
        "neurologist": [
            "Dr. Sanjay Mukherjee – Neuro Health Center",
            "Dr. Ritu Banerjee – Brain Care Clinic",
            "Dr. Arjun Malhotra – Neuro Plus Hospital",
            "Dr. Kunal Das – Mind & Brain Institute"
        ],
        "orthopedic": [
            "Dr. Vikram Singh – Bone & Joint Hospital",
            "Dr. Pankaj Roy – OrthoCare Clinic",
            "Dr. Suman Dey – Joint Relief Center",
            "Dr. Anirban Ghosh – Advanced Ortho"
        ],
        "pediatrician": [
            "Dr. Rina Chatterjee – Child Care Clinic",
            "Dr. Abhishek Paul – Kids Health Center",
            "Dr. Neelima Das – Pediatric Plus",
            "Dr. Sourav Banerjee – Happy Kids Hospital"
        ]
    }

    specialist_map = {
        "1": "cardiologist",
        "2": "dentist",
        "3": "dermatologist",
        "4": "neurologist",
        "5": "orthopedic",
        "6": "pediatrician"
    }

    user_input = state.get("input", "").strip().lower()

    # -------------------------
    # START BOOKING
    # -------------------------
    if "stage" not in state:
        return {
            "stage": "ask_specialist",
            "output": speak(
                "Welcome to our medical booking service.\n\n"
                "Please choose a specialist:\n"
                "1. Cardiologist\n"
                "2. Dentist\n"
                "3. Dermatologist\n"
                "4. Neurologist\n"
                "5. Orthopedic\n"
                "6. Pediatrician"
            )
        }

    # -------------------------
    # ASK SPECIALIST
    # -------------------------
    if state["stage"] == "ask_specialist":
        specialist = specialist_map.get(user_input, user_input)

        if specialist not in doctors:
            return {
                "stage": "ask_specialist",
                "output": speak(
                    "Please select a valid specialist by number (1–6) "
                    "or type the specialist name."
                )
            }

        doctor_list = doctors[specialist]
        numbered = "\n".join(
            f"{i+1}. {doc}" for i, doc in enumerate(doctor_list)
        )

        return {
            "stage": "choose_doctor",
            "specialist": specialist,
            "doctors": doctor_list,
            "output": speak(
                f"You selected {specialist.title()}.\n\n"
                f"Available doctors:\n{numbered}\n\n"
                "Please select a doctor by number."
            )
        }

    # -------------------------
    # CHOOSE DOCTOR (INFO + SELECTION)
    # -------------------------
    if state["stage"] == "choose_doctor":
        # INFO QUESTIONS allowed here
        if not user_input.isdigit():
            return {
                **state,
                "output": speak(
                    "Here is the information you requested. "
                    "When ready, please select a doctor by number to continue."
                )
            }

        index = int(user_input) - 1
        doctor_list = state.get("doctors", [])

        if index < 0 or index >= len(doctor_list):
            return {
                "stage": "choose_doctor",
                "output": speak(
                    "Please select a valid doctor number from the list."
                )
            }

        selected_doctor = doctor_list[index]

        return {
            "stage": "choose_date",
            "selected_doctor": selected_doctor,
            "output": speak(
                f"You selected {selected_doctor}. "
                "Please tell me the appointment date (e.g., Monday or Tomorrow)."
            )
        }

    # -------------------------
    # CHOOSE DATE
    # -------------------------
    if state["stage"] == "choose_date":
        return {
            "stage": "choose_time",
            "appointment_date": user_input,
            "selected_doctor": state["selected_doctor"],
            "output": speak(
                "Please tell me the appointment time (e.g., 10 AM)."
            )
        }

    # -------------------------
    # CHOOSE TIME
    # -------------------------
    if state["stage"] == "choose_time":
        return {
            "stage": "confirm",
            "appointment_time": user_input,
            "appointment_date": state["appointment_date"],
            "selected_doctor": state["selected_doctor"],
            "output": speak(
                f"Please confirm your booking:\n"
                f"Doctor: {state['selected_doctor']}\n"
                f"Date: {state['appointment_date']}\n"
                f"Time: {user_input}\n\n"
                "Type yes to confirm or no to cancel."
            )
        }

    # -------------------------
    # CONFIRM BOOKING
    # -------------------------
    if state["stage"] == "confirm":
        if user_input == "yes":
            return {
                "stage": "completed",
                "output": speak(
                    f"Your appointment with {state['selected_doctor']} "
                    f"on {state['appointment_date']} at {state['appointment_time']} "
                    "has been successfully booked."
                )
            }

        return {
            "stage": "completed",
            "output": speak(
                "Your booking has been cancelled. "
                "Let me know if you need help with anything else."
            )
        }

    # -------------------------
    # SAFE FALLBACK
    # -------------------------
    return {
        **state,
        "output": "I’m here to help. What would you like to do next?"
    }
