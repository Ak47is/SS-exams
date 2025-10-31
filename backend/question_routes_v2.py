"""
Question Routes V2 - Separate Tables Architecture
API endpoints using new question service
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional, Literal
import logging

from question_service_v2 import QuestionServiceV2
from question_models_v2 import (
    MCQQuestion, MCQQuestionData,
    TextInputQuestion, TextInputQuestionData,
    TrueFalseQuestion, TrueFalseQuestionData,
    MatchingQuestion, MatchingQuestionData,
    WritingQuestion, WritingQuestionData,
    MapQuestion, MapQuestionData
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2/questions", tags=["Questions V2"])


# ============================================
# REQUEST MODELS
# ============================================

class CreateMCQRequest(BaseModel):
    """Request to create MCQ question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal['mcq_single', 'mcq_single_reading', 'mcq_multiple', 'mcq_multiple_reading']
    prompt: str
    instructions: Optional[str] = None
    marks: int = 1
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    passage: Optional[str] = None
    passage_id: Optional[str] = None
    # MCQ-specific
    option_a: str
    option_b: str
    option_c: str
    option_d: Optional[str] = None
    option_e: Optional[str] = None
    option_f: Optional[str] = None
    correct_answer_single: Optional[str] = None
    correct_answers_multiple: Optional[str] = None
    context: Optional[str] = None


class CreateTextInputRequest(BaseModel):
    """Request to create text input question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal[
        'sentence_completion', 'sentence_completion_reading',
        'form_completion', 'table_completion', 'table_completion_reading',
        'flowchart_completion', 'flowchart_completion_reading',
        'fill_gaps', 'fill_gaps_short',
        'note_completion', 'summary_completion', 'short_answer'
    ]
    prompt: str
    instructions: Optional[str] = None
    marks: int = 1
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    passage: Optional[str] = None
    passage_id: Optional[str] = None
    # Text input specific
    max_words: int = 3
    min_words: int = 1
    fields: List[Dict[str, Any]]
    layout_type: Literal['simple', 'table', 'form', 'flowchart'] = 'simple'
    layout_data: Optional[Dict[str, Any]] = None


class CreateTrueFalseRequest(BaseModel):
    """Request to create True/False question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal['true_false_ng']
    prompt: Optional[str] = None
    instructions: Optional[str] = None
    marks: int = 1
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    passage: Optional[str] = None
    passage_id: Optional[str] = None
    # True/False specific
    statement: str
    correct_answer: Literal['TRUE', 'FALSE', 'NOT_GIVEN', 'NOT GIVEN', 'NG']
    explanation: Optional[str] = None


class CreateMatchingRequest(BaseModel):
    """Request to create matching question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal['matching', 'matching_headings', 'matching_features', 'matching_endings']
    prompt: str
    instructions: Optional[str] = None
    marks: int = 1
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    audio_url: Optional[str] = None
    passage: Optional[str] = None
    passage_id: Optional[str] = None
    # Matching specific
    items: List[Dict[str, str]]
    options: List[Dict[str, str]]
    correct_matches: Dict[str, str]
    matching_type: Literal['simple', 'headings', 'features', 'endings'] = 'simple'
    allow_reuse: bool = False


class CreateWritingRequest(BaseModel):
    """Request to create writing question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal['writing_task1', 'writing_task2']
    prompt: Optional[str] = None
    instructions: Optional[str] = None
    marks: int = 1
    # Writing specific
    task_description: str
    task_number: Literal[1, 2]
    min_words: int = 150
    max_words: int = 250
    time_limit: int = 20
    rubric: Optional[Dict[str, Any]] = None
    sample_answer: Optional[str] = None
    chart_image_url: Optional[str] = None
    chart_description: Optional[str] = None


class CreateMapRequest(BaseModel):
    """Request to create map labelling question"""
    section_id: str
    track_id: str
    question_number: int
    type: Literal['map_labelling']
    prompt: str
    instructions: Optional[str] = None
    marks: int = 1
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    audio_url: Optional[str] = None
    # Map specific
    map_image_url: str
    labels: List[Dict[str, Any]]
    map_description: Optional[str] = None


# ============================================
# CREATE ENDPOINTS
# ============================================

@router.post("/mcq")
async def create_mcq_question(request: CreateMCQRequest):
    """Create MCQ question"""
    try:
        base_data = {
            'section_id': request.section_id,
            'track_id': request.track_id,
            'question_number': request.question_number,
            'type': request.type,
            'prompt': request.prompt,
            'instructions': request.instructions,
            'marks': request.marks,
            'difficulty': request.difficulty,
            'audio_url': request.audio_url,
            'image_url': request.image_url,
            'passage': request.passage,
            'passage_id': request.passage_id
        }

        mcq_data = {
            'option_a': request.option_a,
            'option_b': request.option_b,
            'option_c': request.option_c,
            'option_d': request.option_d,
            'option_e': request.option_e,
            'option_f': request.option_f,
            'correct_answer_single': request.correct_answer_single,
            'correct_answers_multiple': request.correct_answers_multiple,
            'context': request.context
        }

        result = QuestionServiceV2.create_mcq_question(base_data, mcq_data)

        if result['success']:
            return {'success': True, 'question_id': result['question_id']}
        else:
            raise HTTPException(status_code=400, detail=result.get('error', 'Failed to create question'))

    except Exception as e:
        logger.error(f"Error creating MCQ question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text-input")
async def create_text_input_question(request: CreateTextInputRequest):
    """Create text input question"""
    try:
        base_data = {
            'section_id': request.section_id,
            'track_id': request.track_id,
            'question_number': request.question_number,
            'type': request.type,
            'prompt': request.prompt,
            'instructions': request.instructions,
            'marks': request.marks,
            'difficulty': request.difficulty,
            'audio_url': request.audio_url,
            'image_url': request.image_url,
            'passage': request.passage,
            'passage_id': request.passage_id
        }

        text_input_data = {
            'max_words': request.max_words,
            'min_words': request.min_words,
            'fields': request.fields,
            'layout_type': request.layout_type,
            'layout_data': request.layout_data
        }

        result = QuestionServiceV2.create_text_input_question(base_data, text_input_data)

        if result['success']:
            return {'success': True, 'question_id': result['question_id']}
        else:
            raise HTTPException(status_code=400, detail=result.get('error', 'Failed to create question'))

    except Exception as e:
        logger.error(f"Error creating text input question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/true-false")
async def create_true_false_question(request: CreateTrueFalseRequest):
    """Create True/False/Not Given question"""
    try:
        base_data = {
            'section_id': request.section_id,
            'track_id': request.track_id,
            'question_number': request.question_number,
            'type': request.type,
            'prompt': request.prompt,
            'instructions': request.instructions,
            'marks': request.marks,
            'difficulty': request.difficulty,
            'passage': request.passage,
            'passage_id': request.passage_id
        }

        true_false_data = {
            'statement': request.statement,
            'correct_answer': request.correct_answer,
            'explanation': request.explanation
        }

        result = QuestionServiceV2.create_true_false_question(base_data, true_false_data)

        if result['success']:
            return {'success': True, 'question_id': result['question_id']}
        else:
            raise HTTPException(status_code=400, detail=result.get('error', 'Failed to create question'))

    except Exception as e:
        logger.error(f"Error creating true/false question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# READ ENDPOINTS
# ============================================

@router.get("/{question_id}")
async def get_question(question_id: str, include_answers: bool = False):
    """Get question by ID"""
    try:
        question = QuestionServiceV2.get_question(question_id)

        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        # Convert to frontend format
        frontend_question = QuestionServiceV2.convert_to_frontend_format(question, include_answers)

        return frontend_question

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/section/{section_id}")
async def get_section_questions(section_id: str, include_answers: bool = False):
    """Get all questions for a section"""
    try:
        questions = QuestionServiceV2.get_section_questions(section_id)

        # Convert to frontend format
        frontend_questions = [
            QuestionServiceV2.convert_to_frontend_format(q, include_answers)
            for q in questions
        ]

        return frontend_questions

    except Exception as e:
        logger.error(f"Error getting section questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/track/{track_id}")
async def get_track_questions(track_id: str, include_answers: bool = False):
    """Get all questions for a track"""
    try:
        questions = QuestionServiceV2.get_track_questions(track_id)

        # Convert to frontend format
        frontend_questions = [
            QuestionServiceV2.convert_to_frontend_format(q, include_answers)
            for q in questions
        ]

        return frontend_questions

    except Exception as e:
        logger.error(f"Error getting track questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# DELETE ENDPOINT
# ============================================

@router.delete("/{question_id}")
async def delete_question(question_id: str):
    """Delete question"""
    try:
        result = QuestionServiceV2.delete_question(question_id)

        if result['success']:
            return {'success': True, 'message': 'Question deleted'}
        else:
            raise HTTPException(status_code=400, detail=result.get('error', 'Failed to delete question'))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

