"""為了相容性而保留的匯出；每個模型的實作都放在各自的模組裡。"""
from ._common import ModelReply
from .agent_1_role_play import simulated_respondent_reply
from .agent_2_interview_host import next_interviewer_question
from .agent_3_report_generator import APPROVED, allowed_segment_ids, build_report_draft, revise_report_draft

__all__ = [
    "APPROVED", "ModelReply", "allowed_segment_ids", "build_report_draft",
    "next_interviewer_question", "revise_report_draft", "simulated_respondent_reply",
]