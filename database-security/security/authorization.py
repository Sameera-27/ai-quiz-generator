from database.queries import (
    get_document_by_id,
    get_quiz_by_id,
    get_result_by_id,
)


def can_access_document(user_id: int, document_id: int) -> bool:
    """
    Checks if a user has permission to access a document.
    Returns True if the document exists and belongs to user_id, False otherwise.
    """
    if user_id is None or document_id is None:
        return False

    document = get_document_by_id(document_id)
    if not document:
        return False

    return int(document.get("user_id")) == int(user_id)


def can_access_quiz(user_id: int, quiz_id: int) -> bool:
    """
    Checks if a user has permission to access a quiz.
    Returns True if the quiz exists and belongs to user_id, False otherwise.
    """
    if user_id is None or quiz_id is None:
        return False

    quiz = get_quiz_by_id(quiz_id)
    if not quiz:
        return False

    return int(quiz.get("user_id")) == int(user_id)


def can_access_result(user_id: int, result_id: int) -> bool:
    """
    Checks if a user has permission to access a quiz result.
    Returns True if the result exists and belongs to user_id, False otherwise.
    """
    if user_id is None or result_id is None:
        return False

    result = get_result_by_id(result_id)
    if not result:
        return False

    return int(result.get("user_id")) == int(user_id)
