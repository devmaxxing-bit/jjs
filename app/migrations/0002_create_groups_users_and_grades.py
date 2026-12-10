from django.db import migrations
from django.contrib.auth.hashers import make_password


def create_initial_data(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    User = apps.get_model("auth", "User")
    StudyGroup = apps.get_model("app", "StudyGroup")
    Subject = apps.get_model("app", "Subject")
    Student = apps.get_model("app", "Student")
    Grade = apps.get_model("app", "Grade")

    teacher_group, _ = Group.objects.get_or_create(name="Teacher")
    student_group, _ = Group.objects.get_or_create(name="Student")

    grade_permissions = Permission.objects.filter(
        content_type__app_label="app",
        content_type__model="grade",
        codename__in=[
            "add_grade",
            "change_grade",
            "delete_grade",
            "view_grade",
        ],
    )
    teacher_group.permissions.set(grade_permissions)
    student_group.permissions.set(
        Permission.objects.filter(
            content_type__app_label="app",
            content_type__model="grade",
            codename="view_grade",
        )
    )

    study_group, _ = StudyGroup.objects.get_or_create(name="Группа 1")

    teachers = []
    for username in ("teacher1", "teacher2"):
        user, _ = User.objects.get_or_create(username=username)
        if not user.password:
            user.password = make_password("password")
            user.save()
        user.groups.add(teacher_group)
        teachers.append(user)

    students = []
    for index in range(1, 4):
        username = f"student{index}"
        user, _ = User.objects.get_or_create(username=username)
        if not user.password:
            user.password = make_password("password")
            user.save()
        user.groups.add(student_group)
        profile, _ = Student.objects.get_or_create(user_id=user.id, defaults={
            "group": study_group,
        })
        students.append(profile)

    subjects = []
    for name in ("Математика", "Физика", "Программирование"):
        subject, _ = Subject.objects.get_or_create(name=name)
        subjects.append(subject)

    if not Grade.objects.exists():
        for student_index, student in enumerate(students):
            for subject_index, subject in enumerate(subjects):
                Grade.objects.create(
                    subject=subject,
                    student=student,
                    date=f"2026-12-{(student_index * 3 + subject_index) % 28 + 1:02d}",
                    value=3 + ((student_index + subject_index) % 3),
                )


def remove_initial_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Group = apps.get_model("auth", "Group")
    Grade = apps.get_model("app", "Grade")

    Grade.objects.all().delete()
    User.objects.filter(username__in=[
        "teacher1",
        "teacher2",
        "student1",
        "student2",
        "student3",
    ]).delete()
    Group.objects.filter(name__in=["Teacher", "Student"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_initial_data, remove_initial_data),
    ]
