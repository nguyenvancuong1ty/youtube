"""Animation grammar shared by Director output and the animation worker."""

ACTIONS = frozenset({
    "IDLE", "WALK", "RUN", "SPRINT", "FALL", "JUMP", "THROW", "PICKUP",
    "LOOK", "POINT", "CRAWL", "SWIM", "DIE", "TURN", "WAVE", "REACT",
    "SIT", "STAND",
})
