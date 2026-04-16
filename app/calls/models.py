from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TranscriptMessage(BaseModel):
    role: str
    message: str
    time_in_call_secs: float = 0


class CallSummary(BaseModel):
    id: str = Field(alias="_id")
    conversation_id: Optional[str]        = None
    call_id: Optional[str]                = None
    client_id: Optional[str]              = None
    customer_name: Optional[str]          = None
    customer_id: Optional[str]            = None
    customer_found: Optional[bool]        = None
    category_selected: Optional[str]      = None
    call_outcome: Optional[str]           = None
    satisfaction_indicator: Optional[str] = None
    call_duration_seconds: Optional[int]  = None
    otp_verified: Optional[bool]          = None
    escalation_triggered: Optional[bool]  = None
    audio_url: Optional[str]              = None
    created_at: datetime

    class Config:
        populate_by_name = True


class CallDetail(CallSummary):
    language_used: Optional[str]                 = None
    closing_delivered: Optional[bool]            = None
    otp_attempts: Optional[int]                  = None
    otp_failure_reason: Optional[str]            = None
    application_status_requested: Optional[bool] = None
    application_type: Optional[str]              = None
    application_current_status: Optional[str]    = None
    application_data_retrieved: Optional[bool]   = None
    transaction_status_requested: Optional[bool] = None
    transactions_found: Optional[int]            = None
    transaction_1_type: Optional[str]            = None
    transaction_1_amount: Optional[int]          = None
    transaction_1_status: Optional[str]          = None
    transaction_2_type: Optional[str]            = None
    transaction_2_amount: Optional[int]          = None
    transaction_2_status: Optional[str]          = None
    transaction_data_retrieved: Optional[bool]   = None
    general_query_category: Optional[str]        = None
    query_answered_from_kb: Optional[bool]       = None
    personal_data_requested: Optional[bool]      = None
    transferred_to_secure: Optional[bool]        = None
    total_queries_asked: Optional[int]           = None
    escalation_reason: Optional[str]             = None
    transcript_summary: Optional[str]            = None
    call_summary_title: Optional[str]            = None
    transcript: list[TranscriptMessage]          = []
    updated_at: Optional[datetime]               = None


class CallListResponse(BaseModel):
    calls: list[CallSummary]
    total: int
    page: int
    pages: int
    limit: int
