import re


class PasswordStrength:
    """
    Evaluates the strength of a password.
    """

    def __init__(self):
        pass

    def evaluate(self, password):

        score = 0

        feedback = []

        # Length Check
        if len(password) >= 12:
            score += 25
        else:
            feedback.append("Password should be at least 12 characters long.")

        # Uppercase Check
        if re.search(r"[A-Z]", password):
            score += 15
        else:
            feedback.append("Add at least one uppercase letter.")

        # Lowercase Check
        if re.search(r"[a-z]", password):
            score += 15
        else:
            feedback.append("Add at least one lowercase letter.")

        # Number Check
        if re.search(r"\d", password):
            score += 20
        else:
            feedback.append("Add at least one number.")

        # Special Character Check
        if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            score += 25
        else:
            feedback.append("Add at least one special character.")

        # Determine Strength
        if score >= 90:
            strength = "Very Strong"
        elif score >= 70:
            strength = "Strong"
        elif score >= 50:
            strength = "Medium"
        else:
            strength = "Weak"

        return {
            "password": password,
            "score": score,
            "strength": strength,
            "feedback": feedback
        }

    def print_results(self, result):

        print("\n" + "=" * 60)
        print("PASSWORD STRENGTH ANALYSIS")
        print("=" * 60)

        print(f"Password : {result['password']}")
        print(f"Score    : {result['score']}/100")
        print(f"Strength : {result['strength']}")

        if result["feedback"]:

            print("\nRecommendations:")

            for item in result["feedback"]:
                print(f"- {item}")