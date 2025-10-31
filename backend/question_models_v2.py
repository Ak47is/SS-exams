"""
Question Models V2 - Separate Tables Architecture
Type-safe Pydantic models for all 24 IELTS question types
Replaces JSON payload system with proper typed models
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime
import uuid


# ============================================
# BASE QUESTION MODEL
# ============================================

class QuestionBase(BaseModel):
    """Base question model - common fields for all types"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    section_id: str
    track_id: str
    question_number: int
    type: str
    prompt: Optional[str] = None
    instructions: Optional[str] = None
    marks: int = Field(default=1, ge=0)
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    passage: Optional[str] = None
    passage_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


# ============================================
# MCQ MODELS (4 types)
# ============================================

class MCQQuestionData(BaseModel):
    """MCQ-specific data"""
    option_a: str
    option_b: str
    option_c: str
    option_d: Optional[str] = None
    option_e: Optional[str] = None
    option_f: Optional[str] = None
    correct_answer_single: Optional[str] = Field(None, pattern='^[A-F]$')
    correct_answers_multiple: Optional[str] = None  # "A,B,C" format
    num_required: int = 1
    context: Optional[str] = None

    @validator('correct_answer_single')
    def validate_single_answer(cls, v):
        if v and v not in ['A', 'B', 'C', 'D', 'E', 'F']:
            raise ValueError('Answer must be A, B, C, D, E, or F')
        return v

    @validator('correct_answers_multiple')
    def validate_multiple_answers(cls, v):
        if v:
            answers = v.split(',')
            for ans in answers:
                if ans.strip() not in ['A', 'B', 'C', 'D', 'E', 'F']:
                    raise ValueError('Each answer must be A, B, C, D, E, or F')
        return v


class MCQQuestion(QuestionBase):
    """Complete MCQ question with data"""
    type: Literal['mcq_single', 'mcq_single_reading', 'mcq_multiple', 'mcq_multiple_reading']
    mcq_data: MCQQuestionData


# ============================================
# TEXT INPUT MODELS (14 types)
# ============================================

class TextInputField(BaseModel):
    """Single text input field"""
    label: Optional[str] = None
    answer: str
    acceptable_answers: Optional[List[str]] = Field(default_factory=list)


class TextInputQuestionData(BaseModel):
    """Text input question data"""
    max_words: int = 3
    min_words: int = 1
    fields: List[TextInputField] = Field(max_items=10)
    layout_type: Literal['simple', 'table', 'form', 'flowchart'] = 'simple'
    layout_data: Optional[Dict[str, Any]] = None

    @validator('fields')
    def validate_fields(cls, v):
        if len(v) == 0:
            raise ValueError('At least one field is required')
        if len(v) > 10:
            raise ValueError('Maximum 10 fields allowed')
        return v


class TextInputQuestion(QuestionBase):
    """Complete text input question"""
    type: Literal[
        'sentence_completion', 'sentence_completion_reading',
        'form_completion', 'table_completion', 'table_completion_reading',
        'flowchart_completion', 'flowchart_completion_reading',
        'fill_gaps', 'fill_gaps_short',
        'note_completion', 'summary_completion',
        'short_answer', 'single_answer', 'short_answer_reading',
        'listening_fill_in_gaps'
    ]
    text_input_data: TextInputQuestionData


# ============================================
# TRUE/FALSE/NOT GIVEN MODEL (1 type)
# ============================================

class TrueFalseQuestionData(BaseModel):
    """True/False/Not Given data"""
    statement: str
    correct_answer: Literal['TRUE', 'FALSE', 'NOT_GIVEN', 'NOT GIVEN', 'NG']
    explanation: Optional[str] = None


class TrueFalseQuestion(QuestionBase):
    """Complete True/False/Not Given question"""
    type: Literal['true_false_ng', 'true_false_not_given']
    true_false_data: TrueFalseQuestionData


# ============================================
# MATCHING MODELS (4 types)
# ============================================

class MatchingItem(BaseModel):
    """Item to be matched"""
    id: str
    text: str


class MatchingOption(BaseModel):
    """Option to match with"""
    id: str
    text: str


class MatchingQuestionData(BaseModel):
    """Matching question data"""
    items: List[MatchingItem]
    options: List[MatchingOption]
    correct_matches: Dict[str, str]  # {"item_id": "option_id"}
    matching_type: Literal['simple', 'headings', 'features', 'endings'] = 'simple'
    allow_reuse: bool = False

    @validator('correct_matches')
    def validate_matches(cls, v, values):
        if 'items' in values:
            item_ids = {item.id for item in values['items']}
            for item_id in v.keys():
                if item_id not in item_ids:
                    raise ValueError(f'Match key {item_id} not in items')
        return v


class MatchingQuestion(QuestionBase):
    """Complete matching question"""
    type: Literal['matching', 'matching_headings', 'matching_features', 'matching_endings']
    matching_data: MatchingQuestionData


# ============================================
# WRITING MODELS (2 types)
# ============================================

class WritingRubric(BaseModel):
    """Writing task grading rubric"""
    task_achievement: Optional[Dict[str, Any]] = None
    coherence_cohesion: Optional[Dict[str, Any]] = None
    lexical_resource: Optional[Dict[str, Any]] = None
    grammatical_range: Optional[Dict[str, Any]] = None


class WritingQuestionData(BaseModel):
    """Writing task data"""
    task_description: str
    task_number: Literal[1, 2]
    min_words: int = 150
    max_words: int = 250
    time_limit: int = 20  # minutes
    rubric: Optional[WritingRubric] = None
    sample_answer: Optional[str] = None
    chart_image_url: Optional[str] = None
    chart_description: Optional[str] = None

    @validator('min_words', 'max_words')
    def validate_word_counts(cls, v):
        if v < 0:
            raise ValueError('Word count must be positive')
        return v


class WritingQuestion(QuestionBase):
    """Complete writing question"""
    type: Literal['writing_task1', 'writing_task2']
    writing_data: WritingQuestionData


# ============================================
# MAP LABELLING MODEL (1 type)
# ============================================

class MapLabel(BaseModel):
    """Map label with position and answer"""
    id: str
    x: int  # X coordinate
    y: int  # Y coordinate
    answer: str
    acceptable_answers: Optional[List[str]] = Field(default_factory=list)


class MapQuestionData(BaseModel):
    """Map labelling data"""
    map_image_url: str
    labels: List[MapLabel]
    map_description: Optional[str] = None

    @validator('labels')
    def validate_labels(cls, v):
        if len(v) == 0:
            raise ValueError('At least one label is required')
        return v


class MapQuestion(QuestionBase):
    """Complete map labelling question"""
    type: Literal['map_labelling']
    map_data: MapQuestionData


# ============================================
# UNION TYPE FOR ALL QUESTIONS
# ============================================

from typing import Union

QuestionUnion = Union[
    MCQQuestion,
    TextInputQuestion,
    TrueFalseQuestion,
    MatchingQuestion,
    WritingQuestion,
    MapQuestion
]


# ============================================
# HELPER FUNCTIONS
# ============================================

def get_question_model_for_type(question_type: str):
    """Get the appropriate model class for a question type"""
    type_mapping = {
        # MCQ types
        'mcq_single': MCQQuestion,
        'mcq_single_reading': MCQQuestion,
        'mcq_multiple': MCQQuestion,
        'mcq_multiple_reading': MCQQuestion,
        
        # Text input types
        'sentence_completion': TextInputQuestion,
        'sentence_completion_reading': TextInputQuestion,
        'form_completion': TextInputQuestion,
        'table_completion': TextInputQuestion,
        'table_completion_reading': TextInputQuestion,
        'flowchart_completion': TextInputQuestion,
        'flowchart_completion_reading': TextInputQuestion,
        'fill_gaps': TextInputQuestion,
        'fill_gaps_short': TextInputQuestion,
        'note_completion': TextInputQuestion,
        'summary_completion': TextInputQuestion,
        'short_answer': TextInputQuestion,
        'single_answer': TextInputQuestion,
        'short_answer_reading': TextInputQuestion,
        'listening_fill_in_gaps': TextInputQuestion,

        # True/False
        'true_false_ng': TrueFalseQuestion,
        'true_false_not_given': TrueFalseQuestion,
        
        # Matching types
        'matching': MatchingQuestion,
        'matching_headings': MatchingQuestion,
        'matching_features': MatchingQuestion,
        'matching_endings': MatchingQuestion,
        
        # Writing types
        'writing_task1': WritingQuestion,
        'writing_task2': WritingQuestion,
        
        # Map labelling
        'map_labelling': MapQuestion,
    }
    
    return type_mapping.get(question_type)


def get_table_name_for_type(question_type: str) -> str:
    """Get the database table name for a question type"""
    if question_type in ['mcq_single', 'mcq_single_reading', 'mcq_multiple', 'mcq_multiple_reading']:
        return 'mcq_questions'
    elif question_type in ['sentence_completion', 'sentence_completion_reading', 'form_completion',
                           'table_completion', 'table_completion_reading', 'flowchart_completion',
                           'flowchart_completion_reading', 'fill_gaps', 'fill_gaps_short',
                           'note_completion', 'summary_completion', 'short_answer', 'single_answer',
                           'short_answer_reading', 'listening_fill_in_gaps']:
        return 'text_input_questions'
    elif question_type in ['true_false_ng', 'true_false_not_given']:
        return 'true_false_questions'
    elif question_type in ['matching', 'matching_headings', 'matching_features', 'matching_endings']:
        return 'matching_questions'
    elif question_type in ['writing_task1', 'writing_task2']:
        return 'writing_questions'
    elif question_type == 'map_labelling':
        return 'map_questions'
    else:
        raise ValueError(f'Unknown question type: {question_type}')

