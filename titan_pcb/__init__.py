"""titan_pcb — calculadoras de PCB open source baseadas em normas públicas."""

from .constants import (
    PI,
    SPEED_OF_LIGHT,
    StackupOptions,
    copper_thickness_mil,
    effective_width_mil,
    oz_to_mil,
)

__version__ = "1.6.0"

__all__ = [
    "PI",
    "SPEED_OF_LIGHT",
    "StackupOptions",
    "copper_thickness_mil",
    "effective_width_mil",
    "oz_to_mil",
]
