from models.doctor import DoctorModel


def get_linked_doctor(user):
    if not user:
        return None
    return DoctorModel.get_by_name(user.name)


def doctor_name_matches(user, doctor_name):
    if not user or not doctor_name:
        return False
    return user.name == doctor_name


def doctor_id_matches_user(user, doctor_id):
    doctor = DoctorModel.get_by_id(doctor_id)
    if not doctor:
        return False
    return doctor_name_matches(user, doctor.name)
