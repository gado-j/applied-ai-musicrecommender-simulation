"""Original, editorial paths through VibeMatch's small genre constellation.

These are hand-authored listening ideas, not measured audio similarities,
Spotify classifications, or another music map's data. Stages describe a
musical journey, not increasing coordinate distances.
"""

try:
    from src.genre_space import BY_NAME
except ImportError:
    from genre_space import BY_NAME


DEFAULT_ANCHOR = "dream pop"
BY_CASEFOLDED_NAME = {name.casefold(): name for name in BY_NAME}
STAGE_MODES = (
    ("Stay close", "Stay close"),
    ("Step sideways", "Explore nearby"),
    ("Go further", "Surprise me"),
)

# Each row is (destination, why it belongs in this route), in stage order.
# Musical links are chosen by ear; the map's simple two-axis placement alone
# cannot capture connections like trip-hop's bridge to alternative R&B.
ROUTES = {
    "ambient": (
        ("new age", "Keep the open space and move toward gentler melody."),
        ("drone", "Hold the texture longer and let harmony change more slowly."),
        ("downtempo", "Bring a measured beat into the spacious mix."),
    ),
    "dark ambient": (
        ("drone", "Keep the shadowed tone while stretching it into sustained sound."),
        ("industrial", "Turn the uneasy texture into a sharper mechanical pulse."),
        ("trip-hop", "Add a slow, nocturnal beat to that darkness."),
    ),
    "drone": (
        ("ambient", "Open the sustained tones into a wider soundscape."),
        ("post-rock", "Translate long builds into guitars and live dynamics."),
        ("industrial", "Make the held textures abrasive and mechanical."),
    ),
    "new age": (
        ("ambient", "Keep the calm while letting melody dissolve into space."),
        ("chamber pop", "Carry the softness into arranged, song-led detail."),
        ("downtempo", "Keep the reflective tone and introduce a laid-back beat."),
    ),
    "lo-fi beats": (
        ("instrumental hip-hop", "Keep the dusty samples, with a stronger hip-hop pocket."),
        ("downtempo", "Ease the rhythm into a broader, more spacious mix."),
        ("dream pop", "Keep the hazy intimacy and trade beats for vocal melody."),
    ),
    "trip-hop": (
        ("downtempo", "Keep the slow pulse and smoky atmosphere, with softer edges."),
        ("alternative R&B", "Trade the sample haze for intimate vocals and experimental soul."),
        ("dark ambient", "Keep the after-dark mood, but leave the drums behind."),
    ),
    "downtempo": (
        ("trip-hop", "Keep the slow groove and add darker sample-led texture."),
        ("deep house", "Let the unhurried pulse settle into a flowing club rhythm."),
        ("ambient", "Drop the drums and follow the spacious textures."),
    ),
    "instrumental hip-hop": (
        ("lo-fi beats", "Soften the instrumental groove with dusty, homemade texture."),
        ("jazz rap", "Keep the sample language and bring in jazz harmony and vocals."),
        ("funk", "Follow the pocket back to live bass and syncopation."),
    ),
    "jazz rap": (
        ("instrumental hip-hop", "Keep the jazz-inflected samples and leave room for the beat."),
        ("neo-soul", "Move the jazzy harmony into warm vocal-led soul."),
        ("jazz", "Drop the rap framework and follow improvisation directly."),
    ),
    "neo-soul": (
        ("alternative R&B", "Keep expressive vocals, and stretch the production outward."),
        ("jazz rap", "Trade sung phrasing for rhythmic verses and jazz texture."),
        ("deep house", "Keep the warmth and let the groove run into the club."),
    ),
    "alternative R&B": (
        ("neo-soul", "Keep adventurous vocals, and shift toward a warmer live groove."),
        ("trip-hop", "Follow the intimate late-night mood into sample-heavy beats."),
        ("dark ambient", "Keep the atmosphere and pull the song structure away."),
    ),
    "quiet storm": (
        ("neo-soul", "Keep the intimate soul, with a more modern pocket."),
        ("bedroom pop", "Carry the closeness into a homemade pop setting."),
        ("downtempo", "Keep the late-night pace and shift toward electronics."),
    ),
    "funk": (
        ("disco", "Keep the bass and pocket, and square up the dance pulse."),
        ("afrobeats", "Follow the syncopation into brighter contemporary pop rhythm."),
        ("jazz rap", "Keep groove at the center and bring in jazz-sampling hip-hop."),
    ),
    "disco": (
        ("funk", "Pull the four-on-the-floor back toward live pocket and bass."),
        ("house", "Keep the dance pulse and let electronic repetition take over."),
        ("electropop", "Turn the glitter and hooks into modern synthetic pop."),
    ),
    "afrobeats": (
        ("funk", "Keep the bass-led bounce and emphasize live-band pocket."),
        ("UK garage", "Follow the syncopation into shuffling electronic rhythms."),
        ("disco", "Make the bright rhythmic lift more straight-ahead and dancefloor-led."),
    ),
    "bedroom pop": (
        ("dream pop", "Keep the intimacy, but blur the edges with haze and reverb."),
        ("neo-soul", "Keep close-up vocals, and trade guitars for a deeper soul pocket."),
        ("ambient", "Keep the private, reflective feeling and step away from pop songs."),
    ),
    "dream pop": (
        ("shoegaze", "Keep the haze, and bring guitars and volume forward."),
        ("bedroom pop", "Pull the dreamy sound into a quieter, homemade scale."),
        ("ambient", "Keep the atmosphere but let the vocal hook dissolve."),
    ),
    "shoegaze": (
        ("dream pop", "Keep the reverb cloud and bring melody into focus."),
        ("post-rock", "Follow layered guitars into longer instrumental arcs."),
        ("drone", "Let the guitar wash become sustained texture."),
    ),
    "indie folk": (
        ("folk rock", "Keep the songwriting and add a fuller guitar drive."),
        ("chamber pop", "Dress acoustic intimacy in more detailed arrangements."),
        ("ambient", "Keep the contemplative pace while leaving song form behind."),
    ),
    "folk rock": (
        ("indie folk", "Strip the band back to intimate acoustic storytelling."),
        ("indie rock", "Keep the guitar drive, but lean into alternative hooks."),
        ("post-rock", "Trade compact songs for long guitar-led crescendos."),
    ),
    "chamber pop": (
        ("indie folk", "Keep crafted songs and simplify the arrangement."),
        ("dream pop", "Move detailed melody into a soft, hazy sound."),
        ("new age", "Keep the orchestral calm and leave the pop structure behind."),
    ),
    "jazz": (
        ("bossa nova", "Keep flexible harmony and settle into a gentle Brazilian pulse."),
        ("jazz rap", "Bring improvisational color into beat-led songwriting."),
        ("deep house", "Carry looping harmony into a steady electronic groove."),
    ),
    "bossa nova": (
        ("jazz", "Keep the harmonic play, and open the rhythm to improvisation."),
        ("quiet storm", "Carry the gentle pulse into silky late-night soul."),
        ("downtempo", "Move the unhurried sway into understated electronics."),
    ),
    "post-rock": (
        ("shoegaze", "Keep the guitar layers, but condense them into a dense song."),
        ("drone", "Stretch the slow builds into sustained texture."),
        ("dark ambient", "Keep the cinematic tension while replacing guitars with shadows."),
    ),
    "indie rock": (
        ("folk rock", "Keep guitar songs and lean toward rootsier writing."),
        ("shoegaze", "Push the guitars into a louder, hazier wall."),
        ("synthpop", "Keep the hooks and swap guitar drive for synth momentum."),
    ),
    "synthpop": (
        ("electropop", "Keep synth hooks and brighten the production."),
        ("dream pop", "Take the melody into softer, hazier territory."),
        ("house", "Set the synth palette to a sustained dance pulse."),
    ),
    "synthwave": (
        ("synthpop", "Keep the retro synths, and move toward sharper song hooks."),
        ("dark ambient", "Let the cinematic nostalgia become shadowed texture."),
        ("techno", "Trade retro imagery for direct mechanical propulsion."),
    ),
    "electropop": (
        ("synthpop", "Keep the electronic hooks and tilt toward classic pop form."),
        ("hyperpop", "Amplify the shine, distortion, and vocal processing."),
        ("house", "Reduce the hooks to a steady club groove."),
    ),
    "house": (
        ("deep house", "Keep the four-on-the-floor and soften it into warmer flow."),
        ("disco", "Trace the dance pulse toward a bass-led, live-feeling groove."),
        ("techno", "Pare back the song and tighten the machine rhythm."),
    ),
    "deep house": (
        ("house", "Keep the four-on-the-floor and sharpen the dancefloor energy."),
        ("downtempo", "Slow the groove down and bring back open space."),
        ("ambient", "Keep the fluid atmosphere, but take away the kick."),
    ),
    "techno": (
        ("house", "Keep a club pulse, but let warmth and swing in."),
        ("industrial", "Push the machine rhythm toward harder, rougher texture."),
        ("dark ambient", "Keep the machinery's mood and remove the dance pulse."),
    ),
    "UK garage": (
        ("house", "Straighten the shuffle into a steady club pulse."),
        ("drum and bass", "Keep broken rhythms, and raise the speed and bass pressure."),
        ("trip-hop", "Slow the broken beat and turn it inward and nocturnal."),
    ),
    "drum and bass": (
        ("UK garage", "Keep the bass and breaks, but relax into a shuffling swing."),
        ("industrial", "Keep the intensity, but trade motion for rough machine texture."),
        ("ambient", "Keep the spacious low-end atmosphere but drop the rush."),
    ),
    "hyperpop": (
        ("electropop", "Keep glossy pop hooks and ease back the distortion."),
        ("future bass", "Carry the maximal color into bass-heavy electronic drops."),
        ("industrial", "Follow the distortion toward a harsher mechanical edge."),
    ),
    "future bass": (
        ("electropop", "Keep bright synthetic color with more direct pop hooks."),
        ("synthwave", "Trade kinetic drops for a retro cinematic glow."),
        ("drum and bass", "Keep the bass weight, but swap broad drops for fast breaks."),
    ),
    "industrial": (
        ("techno", "Keep mechanical repetition and add a dancefloor structure."),
        ("dark ambient", "Follow the shadowy texture without the hard percussion."),
        ("shoegaze", "Keep dense abrasion but move it into blown-out guitars."),
    ),
}


def build_trail(anchor: str) -> dict:
    """Return three editorial destinations for a known or fallback anchor."""
    start = BY_CASEFOLDED_NAME.get(
        str(anchor or "").strip().casefold(), DEFAULT_ANCHOR
    )
    choices = [
        {
            "stage": stage,
            "genre": destination,
            "explanation": explanation,
            "mode": mode,
        }
        for (stage, mode), (destination, explanation)
        in zip(STAGE_MODES, ROUTES[start])
    ]
    return {"start": start, "choices": choices}
