from app.services.claim_service import execute_rpc


def get_student_dashboard(user_id):

    return execute_rpc("get_student_dashboard", {"p_actor": str(user_id)})


def get_admin_dashboard(user_id):

    return execute_rpc("get_admin_dashboard", {"p_actor": str(user_id)})
