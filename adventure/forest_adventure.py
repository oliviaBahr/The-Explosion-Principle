#!/usr/bin/env python3
"""
Minimal Text RPG Game Example
A simple adventure game using the TRPG framework with inherited locations
"""

from adventure.actions import actions
from adventure.locations import Clearing, DeeperForest, ForestEntrance


def create_forest_adventure():
    """Create a simple forest adventure game using Location subclasses"""

    # Instantiate the Location classes
    locations = [ForestEntrance(), DeeperForest(), Clearing()]

    # Convert GameActions to list of Action objects for compatibility
    action_list = list(actions.values())

    # Cast to satisfy type checker
    from typing import List, cast

    from framework.actions import Action

    action_list = cast(List[Action], action_list)

    return locations, action_list
