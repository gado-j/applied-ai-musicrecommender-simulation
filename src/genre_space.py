"""An original, small genre constellation for steering discovery.

Coordinates are editorial approximations, not Spotify audio features or
Every Noise data. X runs atmospheric to rhythmic; Y runs organic to electronic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GenreNode:
    name: str
    family: str
    x: int
    y: int
    note: str


NODES = (
    GenreNode("ambient", "Atmospheres", 8, 86, "Immersive sound and texture"),
    GenreNode("dark ambient", "Atmospheres", 12, 72, "Shadowy, spacious electronics"),
    GenreNode("drone", "Atmospheres", 7, 62, "Slow-changing sustained tones"),
    GenreNode("new age", "Atmospheres", 17, 64, "Soft, reflective soundscapes"),
    GenreNode("lo-fi beats", "Beats", 35, 63, "Dusty, mellow instrumental grooves"),
    GenreNode("trip-hop", "Beats", 39, 53, "Nocturnal, downtempo beats"),
    GenreNode("downtempo", "Beats", 29, 73, "Unhurried electronic rhythm"),
    GenreNode("instrumental hip-hop", "Beats", 53, 58, "Sample-led beats without vocals"),
    GenreNode("jazz rap", "Beats", 60, 41, "Hip-hop with jazz texture"),
    GenreNode("neo-soul", "Soul & groove", 63, 27, "Warm, modern soul"),
    GenreNode("alternative R&B", "Soul & groove", 52, 39, "Experimental contemporary R&B"),
    GenreNode("quiet storm", "Soul & groove", 39, 30, "Silky, late-night soul"),
    GenreNode("funk", "Soul & groove", 88, 25, "Elastic bass and deep pocket"),
    GenreNode("disco", "Soul & groove", 91, 47, "Glittering four-on-the-floor groove"),
    GenreNode("afrobeats", "Soul & groove", 86, 38, "Bright, syncopated pop rhythms"),
    GenreNode("bedroom pop", "Indie & pop", 35, 30, "Intimate, homemade pop"),
    GenreNode("dream pop", "Indie & pop", 23, 39, "Hazy melody and soft edges"),
    GenreNode("shoegaze", "Indie & pop", 20, 48, "Guitars blurred into atmosphere"),
    GenreNode("indie folk", "Organic", 28, 12, "Acoustic, intimate storytelling"),
    GenreNode("folk rock", "Organic", 49, 13, "Songwriting with guitar drive"),
    GenreNode("chamber pop", "Organic", 40, 21, "Orchestral detail in pop form"),
    GenreNode("jazz", "Organic", 59, 15, "Improvisation and interplay"),
    GenreNode("bossa nova", "Organic", 68, 13, "Gentle Brazilian pulse"),
    GenreNode("post-rock", "Indie & pop", 27, 44, "Cinematic guitar builds"),
    GenreNode("indie rock", "Indie & pop", 66, 29, "Melodic alternative guitar music"),
    GenreNode("synthpop", "Electronic", 73, 66, "Pop hooks in synthetic color"),
    GenreNode("synthwave", "Electronic", 62, 79, "Retro-futurist electronic pop"),
    GenreNode("electropop", "Electronic", 84, 73, "Glossy electronic pop"),
    GenreNode("house", "Electronic", 86, 82, "Steady dancefloor pulse"),
    GenreNode("deep house", "Electronic", 74, 83, "Warm, fluid house grooves"),
    GenreNode("techno", "Electronic", 92, 94, "Driving machine rhythm"),
    GenreNode("UK garage", "Electronic", 96, 71, "Shuffling club rhythms"),
    GenreNode("drum and bass", "Electronic", 96, 86, "Fast breaks and bass pressure"),
    GenreNode("hyperpop", "Electronic", 86, 61, "Maximal, distorted pop"),
    GenreNode("future bass", "Electronic", 68, 91, "Lush, kinetic electronic drops"),
    GenreNode("industrial", "Electronic", 53, 93, "Harsh mechanical textures"),
)

BY_NAME = {node.name: node for node in NODES}
GENRE_NAMES = tuple(BY_NAME)
FAMILY_COLORS = {
    "Atmospheres": "#95A4FF",
    "Beats": "#81DCD5",
    "Soul & groove": "#F7B267",
    "Indie & pop": "#F08FC0",
    "Organic": "#AAD889",
    "Electronic": "#BE9AFF",
}


def nearby_genres(selected, count=5):
    """Return distinct neighbors of selected nodes in our editorial map."""
    anchors = [BY_NAME[name] for name in selected if name in BY_NAME]
    if not anchors:
        return []
    candidates = [node for node in NODES if node not in anchors]
    candidates.sort(
        key=lambda node: min(
            (node.x - anchor.x) ** 2 + (node.y - anchor.y) ** 2
            for anchor in anchors
        )
    )
    return [node.name for node in candidates[:count]]


def adventurous_genres(selected, count=5):
    """Plausible wider jumps, avoiding the absolute farthest extremes."""
    anchors = [BY_NAME[name] for name in selected if name in BY_NAME]
    if not anchors:
        return []
    distances = sorted(
        (
            min((node.x - anchor.x) ** 2 + (node.y - anchor.y) ** 2 for anchor in anchors),
            node.name,
        )
        for node in NODES if node not in anchors
    )
    midpoint = max(0, len(distances) // 2 - count // 2)
    return [name for _, name in distances[midpoint:midpoint + count]]
