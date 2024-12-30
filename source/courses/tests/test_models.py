from courses.models import (
    Category,
    VideoBlock,
    TextBlock,
    FileBlock,
    CompletedLesson,
    CourseAdvantageBlock,
    CourseGoalBlock,
    CourseAboutProfessionBlock,
    CourseWhatLearnBlock,
)
import pytest


@pytest.mark.django_db
def test_models_category_str():
    """This test Category."""
    category = Category(name="test_category")
    assert str(category) == "test_category"


@pytest.mark.django_db
def test_models_course_str(course_factory):
    """This test Course"""
    course = course_factory(name="test_course")
    assert str(course) == "test_course"


@pytest.mark.django_db
def test_models_module_str(course_factory, module_factory):
    """This test Module"""
    course = course_factory(name="test_course")
    module = module_factory(name="test_module", course=course)
    assert str(module) == f"{course.name}: test_module"


@pytest.mark.django_db
def test_models_lesson_str(lesson_factory, module_factory):
    """This test Lesson"""
    module = module_factory(name="test_module")
    lesson = lesson_factory(name="test_lesson", module=module)
    assert str(lesson) == f"{module.name}: test_lesson"


@pytest.mark.django_db
def test_models_topic_str(course_factory, topic_factory):
    """This test Topic"""
    course = course_factory(name="test_course")
    topic = topic_factory(name="test_topic", course=course)
    assert str(topic) == f"{course.name}: test_topic"


@pytest.mark.django_db
def test_models_video_block_str(lesson_factory):
    """This test VideoBlock"""
    lesson = lesson_factory(name="test_lesson")
    video_block = VideoBlock(lesson=lesson, video_id="test_video_id")
    assert str(video_block) == f"{lesson.name}: test_video_id"


@pytest.mark.django_db
def test_models_text_block_str(lesson_factory):
    """This test TextBlock"""
    lesson = lesson_factory(name="test_lesson")
    text_block = TextBlock(lesson=lesson, content="test_content")
    assert str(text_block) == f"{lesson.name}: test_content"


@pytest.mark.django_db
def test_models_file_block_str(lesson_factory):
    """This test FileBlock"""
    lesson = lesson_factory(name="test_lesson")
    file_block = FileBlock(lesson=lesson, name="test_file_block")
    assert str(file_block) == f"{lesson.name}: test_file_block"


@pytest.mark.django_db
def test_models_review_str(course_factory, review_factory):
    """This test Review"""
    course = course_factory(name="test_lesson")
    review = review_factory(course=course, rating=4)
    assert str(review) == f"{course.name}: 4"


@pytest.mark.django_db
def test_models_completed_lesson_str(lesson_factory, user_factory):
    """This test CompletedLesson"""
    lesson = lesson_factory(name="test_lesson")
    user = user_factory.create()
    completed_lesson = CompletedLesson(lesson=lesson, user=user)
    assert (
        str(completed_lesson)
        == f"{user} completed {lesson.name} at {completed_lesson.created_at}"
    )


@pytest.mark.django_db
def test_models_course_group_str(course_factory, course_group_factory):
    """This test CourseGroup"""
    course = course_factory(name="test_course")
    course_group = course_group_factory(course=course, name="test_course_group")
    assert str(course_group) == f"test_course_group - {course.name}"


@pytest.mark.django_db
def test_models_course_advantage_block_str(course_factory):
    """This test CourseAdvantageBlock"""
    course = course_factory(name="test_course")
    course_advantage_block = CourseAdvantageBlock(
        course=course, name="test_course_advantage_block"
    )
    assert str(course_advantage_block) == f"test_course_advantage_block - {course.name}"


@pytest.mark.django_db
def test_models_course_goal_block_str(course_factory):
    """This test CourseGoalBlock"""
    course = course_factory(name="test_course")
    course_goal_block = CourseGoalBlock(course=course, name="test_course_goal_block")
    assert str(course_goal_block) == f"test_course_goal_block - {course.name}"


@pytest.mark.django_db
def test_models_course_profession_block_str(course_factory):
    """This test CourseProfessionBlock"""
    course = course_factory(name="test_course")
    course_profession_block = CourseAboutProfessionBlock(
        course=course, name="test_course_profession_block"
    )
    assert (
        str(course_profession_block) == f"test_course_profession_block - {course.name}"
    )


@pytest.mark.django_db
def test_models_course_what_learn_str(course_factory):
    """This test CourseWhatLearnBlock"""
    course = course_factory(name="test_course")
    course_what_learn_block = CourseWhatLearnBlock(
        course=course, name="test_course_what_learn_block"
    )
    assert (
        str(course_what_learn_block) == f"test_course_what_learn_block - {course.name}"
    )


@pytest.mark.django_db
def test_models_enrolled_course_str(
    course_factory, user_factory, enrolled_course_factory
):
    """This test EnrolledCourse"""
    course = course_factory(name="test_course")
    user = user_factory.create()
    enrolled_course = enrolled_course_factory(course=course, user=user)
    assert str(enrolled_course) == f"{user} - {course.name}"
