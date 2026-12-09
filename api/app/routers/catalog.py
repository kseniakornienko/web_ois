from fastapi import APIRouter, HTTPException, status

from app import storage
from app.schemas import Club, ClubCreate, ErrorResponse, Room

router = APIRouter(prefix="/api", tags=["Справочники"])

NOT_FOUND = {404: {"model": ErrorResponse, "description": "Клуб не найден"}}
CONFLICT = {409: {"model": ErrorResponse, "description": "Название занято или клуб используется"}}
VALIDATION_ERROR = {422: {"model": ErrorResponse, "description": "Название клуба не прошло проверку"}}


def get_club_or_404(club_id: int) -> dict:
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    return club


def name_is_taken(name: str, club_id: int | None = None) -> bool:
    normalized_name = name.casefold()
    return any(
        club["id"] != club_id and club["name"].casefold() == normalized_name
        for club in storage.CLUBS.values()
    )


@router.get("/clubs", response_model=list[Club], summary="Клубы")
def list_clubs():
    return list(storage.CLUBS.values())


@router.get(
    "/clubs/{club_id}",
    response_model=Club,
    responses={404: {"model": ErrorResponse, "description": "Клуб не найден"}},
    summary="Один клуб",
)
def get_club(club_id: int):
    return get_club_or_404(club_id)


@router.post(
    "/clubs",
    response_model=Club,
    status_code=status.HTTP_201_CREATED,
    responses={**CONFLICT, **VALIDATION_ERROR},
    summary="Создать клуб",
    description="Создаёт клуб с уникальным названием без учёта регистра.",
)
def create_club(payload: ClubCreate):
    if name_is_taken(payload.name):
        raise HTTPException(status.HTTP_409_CONFLICT, "Клуб с таким названием уже существует")
    club = {"id": storage.next_club_id(), "name": payload.name}
    storage.CLUBS[club["id"]] = club
    return club


@router.patch(
    "/clubs/{club_id}",
    response_model=Club,
    responses={**NOT_FOUND, **CONFLICT, **VALIDATION_ERROR},
    summary="Переименовать клуб",
    description="Изменяет название клуба, если новое название ещё не занято.",
)
def update_club(club_id: int, payload: ClubCreate):
    club = get_club_or_404(club_id)
    if name_is_taken(payload.name, club_id=club_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Клуб с таким названием уже существует")
    club["name"] = payload.name
    return club


@router.delete(
    "/clubs/{club_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**NOT_FOUND, **CONFLICT},
    summary="Удалить клуб",
    description="Удаляет клуб, только если с ним не связано ни одного мероприятия.",
)
def delete_club(club_id: int):
    get_club_or_404(club_id)
    event_count = sum(event["club_id"] == club_id for event in storage.EVENTS.values())
    if event_count:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Нельзя удалить клуб: связанных мероприятий — {event_count}",
        )
    del storage.CLUBS[club_id]


@router.get("/rooms", response_model=list[Room], summary="Аудитории")
def list_rooms():
    return list(storage.ROOMS.values())
