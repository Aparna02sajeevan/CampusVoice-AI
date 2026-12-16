
def recommend_department(description, category):
    text = description.lower()

    if category == "technical_issues":
        return "IT Department"

    if category == "mess_food":
        return "Mess Administration"

    if category == "cleanliness":
        return "Housekeeping Department"

    if category == "academics":
        return "Academic Department"

    if category == "infrastructure":
        return "Maintenance Department"

    if category == "ragging":
        return "Anti-Ragging Committee"

    return "General Administration"
