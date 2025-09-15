from flask import Flask, request, render_template, session, redirect, url_for
import random
import requests
api_url="https://ba14b31150d9.ngrok-free.app//"
REMOTE_API_URL =api_url+"generate"

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # Needed for session management

# Define a list of recommended questions
recommended_questions = [
    "What age is the minimum requirement for applying for a driving licence in India?",
    "Are there restrictions on the types of vehicles a learner's licence holder can drive?",
    "What is the validity period of a learner's licence once it is issued?",
    "How does the MV Act address the issue of driving under the influence of alcohol or drugs?",
    "What is the process for appealing a refusal or revocation of a driving licence?",
    "What penalties are imposed for driving without a valid licence?",
    "Can a foreign national drive in India using their home country’s driving licence?",
    "What documents must a driver always carry while driving a motor vehicle in India?",
    "What are the speed limits prescribed for different types of roads and vehicles under CMVR?",
    "Can you modify your vehicle’s structure or engine after registration?",
    "Are there any rules regarding the use of headlights, fog lamps, and high beams during night driving?",
    "What are the rules regarding the change of residence of a vehicle owner?",
    "When is a no-objection certificate required for vehicle registration?",
    "What steps must be taken to register a vehicle that has been brought into a new state?",
    "What is the process for obtaining a fitness certificate for a transport vehicle?",
    "Under what circumstances can a transport permit be cancelled or suspended?",
    "What are the general conditions attached to all types of transport permits?",
    "What are the penalties for allowing an unauthorized person to drive a motor vehicle?",
    "What constitutes ‘dangerous driving’ under the Act and what are its consequences?",
    "What compensation is provided in the case of hit-and-run accidents?"
]

@app.route("/", methods=["GET", "POST"])
def home():
    # Randomly select one question for the initial load
    recommended_question = random.choice(recommended_questions)

    # Initialize history if not present
    if "history" not in session:
        session["history"] = []

    # POST (user submitted a query)
    if request.method == "POST":
        user_query = request.form["query"]

        try:
            response = requests.post(
                REMOTE_API_URL,
                json={"query": user_query},
                timeout=30
            )
            if response.status_code == 200:
                answer = response.json().get("response", "No response received.")
            else:
                answer = "Error from LLM server: " + response.text
        except Exception as e:
            answer = f"Error: {str(e)}"

        # Add to session history
        session["history"].append({
            "query": user_query,
            "response": answer
        })
        # Mark session as modified so Flask saves nested changes
        session.modified = True

        return render_template(
            "index.html",
            response=answer,
            history=session["history"],
            recommended_question=recommended_question,
            all_questions=recommended_questions
        )

    # GET (initial load or refresh)
    return render_template(
        "index.html",
        response=None,
        history=session["history"],
        recommended_question=recommended_question,
        all_questions=recommended_questions
    )

@app.route("/clear_history", methods=["POST"])
def clear_history():
    session["history"] = []
    session.modified = True
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)
