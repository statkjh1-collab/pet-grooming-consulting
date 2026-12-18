from datetime import date as _date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

WaterSupply = Literal["가능", "불가", "미확인"]
PropertyStatus = Literal["관심", "유력", "보류", "제외"]
POIType = Literal[
    "경쟁미용실", "동물병원_주간", "동물병원_24시", "유치원호텔", "펫샵", "미용학원", "애견카페"
]
POIRelation = Literal["경쟁", "제휴후보", "응급대응", "수요파이프라인"]
EvidenceType = Literal["고객이력", "앱사용후기", "컨설팅후기", "스튜디오수요", "시장데이터", "기타"]
ProgramType = Literal["서류심사형", "오디션형", "기타"]
ProgramStatus = Literal["관심", "지원예정", "지원함", "제외"]
EligibilityStatus = Literal["해당", "비해당", "확인필요"]


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    why: str
    done: bool
    done_at: datetime | None
    memo: str
    order: int


class ItemUpdate(BaseModel):
    done: bool | None = None
    memo: str | None = None


class GroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    order: int
    items: list[ItemRead]


class StageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    key: str
    title: str
    period_label: str
    gate_signal: str
    order: int
    groups: list[GroupRead]
    total_items: int
    completed_items: int
    progress_pct: float


class PriceHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recorded_at: _date
    deposit: int
    monthly_rent: int
    is_vacant: bool
    note: str


class PriceHistoryCreate(BaseModel):
    recorded_at: _date | None = None
    deposit: int
    monthly_rent: int
    is_vacant: bool = True
    note: str = ""


class PropertyBase(BaseModel):
    name: str
    landmark: str = ""
    address: str = ""
    floor: int | None = None
    area_pyeong: float
    deposit: int = 0
    monthly_rent: int = 0
    maintenance_fee: int | None = None
    key_money: int | None = None
    negotiable: bool = False
    expandable: bool = False
    expansion_note: str = ""
    prev_business: str = ""
    water_supply: WaterSupply = "미확인"
    electric_capacity: str = ""
    status: PropertyStatus = "관심"
    visited_at: _date | None = None
    memo: str = ""


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    name: str | None = None
    landmark: str | None = None
    address: str | None = None
    floor: int | None = None
    area_pyeong: float | None = None
    deposit: int | None = None
    monthly_rent: int | None = None
    maintenance_fee: int | None = None
    key_money: int | None = None
    negotiable: bool | None = None
    expandable: bool | None = None
    expansion_note: str | None = None
    prev_business: str | None = None
    water_supply: WaterSupply | None = None
    electric_capacity: str | None = None
    status: PropertyStatus | None = None
    visited_at: _date | None = None
    memo: str | None = None


class PropertyRead(PropertyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    price_history: list[PriceHistoryRead] = []
    rent_per_pyeong: float
    annual_rent: int
    initial_cost: int
    unresolved_checks: list[str]


class MarketSummary(BaseModel):
    count: int
    area_min: float | None
    area_max: float | None
    deposit_min: int | None
    deposit_max: int | None
    rent_min: int | None
    rent_max: int | None
    rent_per_pyeong_avg: float | None


class POIBase(BaseModel):
    name: str
    type: POIType
    address: str = ""
    lat: float | None = None
    lng: float | None = None
    hours: str = ""
    rating: float | None = None
    relation: POIRelation
    note: str = ""


class POICreate(POIBase):
    pass


class POIUpdate(BaseModel):
    name: str | None = None
    type: POIType | None = None
    address: str | None = None
    lat: float | None = None
    lng: float | None = None
    hours: str | None = None
    rating: float | None = None
    relation: POIRelation | None = None
    note: str | None = None


class POIRead(POIBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class MarketStorePoint(BaseModel):
    name: str
    category: str
    dong: str
    address: str
    lat: float
    lon: float
    is_grooming_estimate: bool


class MarketDongBreakdown(BaseModel):
    dong: str
    total: int
    categories: dict[str, int]


class MarketGroomingEstimate(BaseModel):
    keyword_count: int
    base_count: int
    keywords: list[str]
    note: str


class MarketDistribution(BaseModel):
    region: str
    snapshot_month: str
    fetched_at: datetime
    category_order: list[str]
    total_stores: int
    citywide_categories: dict[str, int]
    by_dong: list[MarketDongBreakdown]
    points: list[MarketStorePoint]
    grooming_estimate: MarketGroomingEstimate


class MarketTrendPoint(BaseModel):
    snapshot_month: str
    total_stores: int
    category_counts: dict[str, int]
    net_change: int | None


class MarketStoreChange(BaseModel):
    name: str
    category: str
    dong: str
    address: str


class MarketChanges(BaseModel):
    from_month: str | None
    to_month: str
    new_stores: list[MarketStoreChange]
    removed_stores: list[MarketStoreChange]


class EvidenceBase(BaseModel):
    type: EvidenceType
    content: str
    source: str = ""
    date: _date
    attachment: str = ""


class EvidenceCreate(EvidenceBase):
    pass


class EvidenceUpdate(BaseModel):
    type: EvidenceType | None = None
    content: str | None = None
    source: str | None = None
    date: _date | None = None
    attachment: str | None = None


class EvidenceRead(EvidenceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class ScheduleBase(BaseModel):
    phase: str
    start_date: _date
    end_date: _date
    is_estimated: bool = False
    note: str = ""
    alert: bool = False


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    phase: str | None = None
    start_date: _date | None = None
    end_date: _date | None = None
    is_estimated: bool | None = None
    note: str | None = None
    alert: bool | None = None


class ScheduleRead(ScheduleBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    program_id: int


class SupportProgramBase(BaseModel):
    name: str
    agency: str = ""
    type: ProgramType
    status: ProgramStatus = "관심"
    eligibility: str = ""
    is_eligible: EligibilityStatus = "확인필요"
    selection_size: str = ""
    initial_support: str = ""
    max_support: str = ""
    evaluation: str = ""
    region_note: str = ""
    apply_url: str = ""
    fit_score: int = 3
    fit_reason: str = ""
    memo: str = ""


class SupportProgramCreate(SupportProgramBase):
    pass


class SupportProgramUpdate(BaseModel):
    name: str | None = None
    agency: str | None = None
    type: ProgramType | None = None
    status: ProgramStatus | None = None
    eligibility: str | None = None
    is_eligible: EligibilityStatus | None = None
    selection_size: str | None = None
    initial_support: str | None = None
    max_support: str | None = None
    evaluation: str | None = None
    region_note: str | None = None
    apply_url: str | None = None
    fit_score: int | None = None
    fit_reason: str | None = None
    memo: str | None = None


class SupportProgramRead(SupportProgramBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    schedules: list[ScheduleRead] = []


class EligibilityCheckUpdate(BaseModel):
    checked: bool | None = None
    note: str | None = None


class EligibilityCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    checked: bool
    checked_at: datetime | None
    note: str
    order: int


DeliverableCategory = Literal["사업계획서", "발표자료", "커리큘럼", "기타"]


class DeliverableBase(BaseModel):
    title: str
    category: DeliverableCategory
    version: str = ""
    date: _date
    memo: str = ""


class DeliverableCreate(DeliverableBase):
    file_name: str = ""
    file_type: str = ""
    # 파일 원본을 base64로 전달 (multipart 의존성 없이 JSON으로 업로드)
    file_base64: str | None = None


class DeliverableRead(DeliverableBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    file_type: str
    file_size: int
    created_at: datetime
