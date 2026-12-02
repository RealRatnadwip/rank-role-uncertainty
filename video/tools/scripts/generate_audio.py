"""Generate narration tracks (edge-tts), timing manifests, SRT/VTT captions, original documentary music, and SFX."""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

VIDEO_ROOT = Path(__file__).resolve().parents[2]
AUDIO_DIR = VIDEO_ROOT / "assets" / "audio"
SEG_DIR = AUDIO_DIR / "segments"
MUSIC_DIR = VIDEO_ROOT / "assets" / "music"
SFX_DIR = VIDEO_ROOT / "assets" / "sfx"
EXPORTS_DIR = VIDEO_ROOT / "exports"

_IS_WIN = sys.platform == "win32"
FFMPEG = str(Path.home() / ".local" / "bin" / "ffmpeg.exe") if _IS_WIN else (shutil.which("ffmpeg") or str(Path.home() / ".local" / "bin" / "ffmpeg"))
FFPROBE = str(Path.home() / ".local" / "bin" / "ffprobe.exe") if _IS_WIN else (shutil.which("ffprobe") or str(Path.home() / ".local" / "bin" / "ffprobe"))
SAMPLE_RATE = 48000
VOICE_NAME = "en-US-AndrewNeural"
VOICE_RATE = "-4%"
VOICE_PITCH = "-2Hz"


# Structured narration beats: (scene_id, beat_id, pause_after_sec, spoken_text, caption_text)
LONG_FORM_BEATS: list[tuple[str, str, float, str, str]] = [
    ("scene01", "s01_01", 0.35, "Most writing about dating assumes there is a secret list somewhere.", "Most writing about dating assumes there is a secret list somewhere."),
    ("scene01", "s01_02", 0.40, "A first choice, a second choice, and a quiet runner-up waiting in line.", "A first choice, a second choice, and a quiet runner-up waiting in line."),
    ("scene01", "s01_03", 0.60, "So when someone refuses to tell you where you stand, the usual explanation is that they're hiding the list.", "When someone won't tell you where you stand, we assume they're hiding the list."),
    ("scene01", "s01_04", 0.30, "But look closely at how people actually allocate their time.", "Look closely at how people actually allocate their time."),
    ("scene01", "s01_05", 0.25, "One person gets the weekend dinners. Another gets the two a.m. voice notes when something goes wrong.", "One gets weekend dinners. Another gets the 2 a.m. voice notes."),
    ("scene01", "s01_06", 0.55, "A third helps sort out logistics when life gets messy. And a fourth gets a check-in every few weeks, just warm enough to keep the thread alive.", "A third handles logistics. A fourth gets a check-in every few weeks."),
    ("scene01", "s01_07", 0.90, "Then one day, someone finally asks: So what are we?", "Then one day, someone asks: \"So what are we?\""),
    ("scene01", "s01_08", 0.80, "There's always a pause after that question. And maybe the pause isn't dishonesty. Maybe the list never existed at all.", "Maybe the pause isn't dishonesty. Maybe the list never existed."),

    ("scene02", "s02_01", 0.40, "Classical matching theory, from Gale and Shapley's 1962 marriage model onward, starts with a total order. Every candidate gets an integer rank: one, two, three, four.", "Classical matching theory (Gale–Shapley, 1962) starts with a total order."),
    ("scene02", "s02_02", 0.45, "That works fine when you're comparing things along a single dimension.", "That works when comparing candidates along a single dimension."),
    ("scene02", "s02_03", 0.35, "The trouble starts when partners stop being interchangeable substitutes and start specializing in different jobs.", "The trouble starts when partners specialize in different roles."),
    ("scene02", "s02_04", 0.35, "If person one leads on public social visibility, person two leads on emotional support, and person three leads on practical reliability, no pair Pareto-dominates another.", "When G1, G2, and G3 peak on disjoint roles, no one Pareto-dominates."),
    ("scene02", "s02_05", 0.45, "You can't flatten three incomparable peaks onto one ladder without throwing information away.", "Flattening incomparable peaks onto one ladder discards structure."),
    ("scene02", "s02_06", 0.45, "Even pairwise majority voting across weekly contexts fails. Across weekday logistics, Friday debriefs, and Saturday nights, preference can cycle: one beats two, two beats three, and three beats one.", "Pairwise context voting can even cycle: G1 ≻ G2 ≻ G3 ≻ G1."),
    ("scene02", "s02_07", 0.75, "So asking who is first, without specifying a context, is asking for a number the system hasn't even defined.", "Asking \"who is first?\" without a context asks for an undefined number."),

    ("scene03", "s03_01", 0.35, "To study this cleanly, Relational Superposition Theory replaces the one-dimensional list with a non-negative role matrix M.", "RST replaces the 1D list with a non-negative role matrix M."),
    ("scene03", "s03_02", 0.40, "Each row is a partner, G one through G four. Each column is a distinct relational role: public visibility, emotional support, practical help, weekend leisure, and low-cadence contingency.", "Rows are partners G1–G4; columns are five distinct functional roles."),
    ("scene03", "s03_03", 0.35, "Dividing each column by its total activity, with a zero-column guard so an unused role never divides by zero, gives a normalized matrix M tilde.", "Zero-safe column normalization yields M̃ (guarding empty roles)."),
    ("scene03", "s03_04", 0.45, "Notice the structure: G one leads visibility, G two leads emotional support, G three leads practical help, and G four leads weekends and reserve check-ins.", "Each partner dominates at least one distinct column of M̃."),
    ("scene03", "s03_05", 0.35, "Now suppose you try to force a single ranking anyway by taking a weighted average across the roles using a context vector alpha.", "Forcing a scalar score G_i(α) = Σ α_j M̃_ij requires context weights α."),
    ("scene03", "s03_06", 0.35, "Weight public visibility heavily, and G one takes rank one at zero point four one seven.", "Under visibility weights α_vis, G1 leads at 0.4167."),
    ("scene03", "s03_07", 0.45, "Shift weight to emotional and practical support during a hard week, and G two jumps to rank one at zero point three five one.", "Under support weights α_sup, rank 1 flips to G2 at 0.3508."),
    ("scene03", "s03_08", 0.80, "Sample a thousand random context weightings across those five roles, and every single partner wins rank one at least nineteen percent of the time. The matrix has no universal winner—only context-dependent rankings.", "Across 1,000 Dirichlet weightings, all four partners win rank 1 (19%–33%)."),

    ("scene04", "s04_01", 0.40, "Now here is where the math gets surprisingly sharp—and where an earlier version of this model actually caught and fixed a subtle mistake.", "Here is where an earlier version of the model fixed a subtle flaw."),
    ("scene04", "s04_02", 0.35, "We can track overall attention with a normalized weight vector w, or lift those weights into unit complex amplitudes Psi, where partner i's weight equals the squared modulus of a sub i.", "Weights w ∈ Δ^(n-1) lift to unit state |Ψ⟩ = Σ a_i |e_i⟩ ⊗ |G_i⟩."),
    ("scene04", "s04_03", 0.45, "To be clear: human dating isn't literally quantum mechanics. Complex amplitudes are an algebraic tool for modeling how conversational contexts rotate evaluation—without claiming feelings carry measurable physical phases.", "Algebraic analogy only—not literal quantum physics or measured phases."),
    ("scene04", "s04_04", 0.35, "Now, the trap. Early on, it's tempting to say: if at least two partners have positive weights, then every weight w sub k is strictly less than one—therefore, nobody is first.", "The trap: assuming w_k < 1 for all k means nobody is first."),
    ("scene04", "s04_05", 0.35, "That inference is false. Look at zero point nine nine, zero point zero one. Both weights are positive. Both are strictly less than one. Yet by competition ordinal rank, partner one is undeniably rank one.", "Counterexample w = (0.99, 0.01): every w_k < 1, yet G1 is still Rank 1."),
    ("scene04", "s04_06", 0.80, "Sub-unit weight only rules out monopoly. Genuine rank-one indeterminacy requires either a shared maximum—two or more partners tied at the top—or shifting contexts that keep reversing who leads.", "True rank-1 indeterminacy requires SharedMaximum ties or context reversals."),

    ("scene05", "s05_01", 0.40, "That context sensitivity brings us to the central construction of the paper: the Rank-Role Uncertainty Principle.", "This brings us to the central Rank-Role Uncertainty construction."),
    ("scene05", "s05_02", 0.35, "Represent the question where do I stand as a Hermitian rank operator R, and what am I to you as a role-evaluation operator L.", "Model \"where do I stand?\" as R̂ and \"what am I to you?\" as L̂."),
    ("scene05", "s05_03", 0.45, "When both questions are evaluated in the exact same fixed context—rotation angle gamma equals zero—both matrices are diagonal in the same basis. Diagonal matrices always commute: R L minus L R equals zero.", "At zero context rotation (γ = 0), diagonal operators commute: [R̂, L̂] = 0."),
    ("scene05", "s05_04", 0.35, "But human conversations don't stay in one basis. A late-night crisis or a weekend trip rotates the role frame by a unitary transformation U of gamma.", "Context shifts rotate the role basis via L̂(γ) = U(γ)† D_L U(γ)."),
    ("scene05", "s05_05", 0.45, "Now order matters. Measuring rank first disturbs the role state; measuring role first disturbs the rank distribution. The commutator of R and L is no longer zero.", "When γ ≠ 0, [R̂, L̂] ≠ 0: measurement order changes the outcome."),
    ("scene05", "s05_06", 0.35, "At this point, R S T invokes an established theorem of finite-dimensional Hilbert spaces—not an invention of dating theory—proved by H. P. Robertson in 1929 and tightened by Erwin Schrödinger in 1930.", "RST applies the established Robertson (1929) & Schrödinger (1930) bounds."),
    ("scene05", "s05_07", 0.45, "Delta R times Delta L is at least Schrödinger's covariance bound B sub S of Psi, which is itself at least half the magnitude of the expected commutator, kappa sub R.", "ΔR · ΔL ≥ B_S(Ψ) = √(Cov² + κ_R²) ≥ ½|⟨[R̂, L̂]⟩| = κ_R."),
    ("scene05", "s05_08", 0.40, "Look at a concrete two-by-two witness formally verified in Lean 4: with unitary rotation U two and state Psi two equals three-fifths, four-fifths, rank dispersion is zero point four eight, role dispersion is about zero point nine nine seven, and their product hits zero point four seven eight five two.", "Verified 2×2 witness: ΔR = 0.48, ΔL ≈ 0.997, ΔR·ΔL ≈ 0.47852 = B_S."),
    ("scene05", "s05_09", 0.80, "That saturates Schrödinger's bound cleanly, strictly above Robertson's commutator floor of zero point four six zero eight. Across three thousand two hundred random states, zero states violate either inequality.", "Across 3,200 Haar-random states (d = 2..5), 0 violations occurred."),

    ("scene06", "s06_01", 0.35, "So what breaks the superposition?", "So what breaks the superposition?"),
    ("scene06", "s06_02", 0.40, "In R S T, any direct status inquiry—so what are we, a holiday scheduling collision, or an ultimatum—is called a poke, denoted calligraphic P.", "A direct status inquiry (\"So what are we?\") is formalized as a poke P."),
    ("scene06", "s06_03", 0.45, "Right after a poke arrives, there is often a brief latency spike: the twenty-minute typing indicator while the system tries to resolve two incompatible bases at once.", "A poke triggers a latency spike (the silence phase τ_s) prior to resolution."),
    ("scene06", "s06_04", 0.35, "What happens next isn't one single operation—it's two mathematically distinct branches.", "What follows is two mathematically distinct branches—not one operation."),
    ("scene06", "s06_05", 0.40, "In projective selection, the focal agent commits to partner k via orthogonal projection P sub k Psi normalized, with probability w sub k. Rank entropy drops abruptly to zero bits.", "Branch 1 (Projective selection): |Ψ⟩ → P_k|Ψ⟩ / ‖P_k|Ψ⟩‖, entropy → 0."),
    ("scene06", "s06_06", 0.80, "In the second branch, the queried partner dislikes the answer and leaves. That's subspace removal and renormalization: from zero point four zero, zero point three five, zero point two five, removing partner two rescales the survivors to zero point six one five and zero point three eight five—until n equals one leaves an empty state.", "Branch 2 (Exit renormalization): w'_i = w_i / (1 − w_k), bounded at n = 1."),

    ("scene07", "s07_01", 0.35, "Around that core algebra, the monograph adds three dynamical extensions.", "Around the core algebra, RST adds three dynamical extensions."),
    ("scene07", "s07_02", 0.40, "First, Markov attention drift. Switching across weekday, weekend, and stress transition matrices keeps attention oscillating—and separates time spent from structural importance.", "1. Periodic Markov drift keeps entropy positive and shifts occupancy."),
    ("scene07", "s07_03", 0.45, "Weekend inertia pushes partner four to thirty-eight percent of weekly occupancy, even though partner four ranks last in static support. Simulating a Markov chain doesn't prove human brains are Markovian; it illustrates how schedule shifts sustain ambiguity.", "Synthetic model: G4 hits 0.3779 occupancy despite 0.1458 support score."),
    ("scene07", "s07_04", 0.45, "Second, social-graph decoherence. If partners share mutual friends, a poke can propagate across acquaintance edges. While infinite-tree branching puts unit reproduction at density zero point one nine eight, an eight-node graph transitions smoothly—already producing twenty-nine percent cascades around q equals zero point two zero.", "2. Finite n = 8 graphs show smooth percolation crossovers (29.3% at q = 0.20)."),
    ("scene07", "s07_05", 0.80, "Third, optionality. Mathematically, the binomial probability of sustaining two or more concurrent connections rises strictly with pool size n, until daily time budgets cap active slots around three to five. Whether perceived attractiveness actually increases n of A remains an open empirical conjecture.", "3. Binomial P(K ≥ 2) rises with n (capped by B_max = 3); n(A) is conjectural."),

    ("scene08", "s08_01", 0.35, "That honesty about boundaries is what holds the framework together.", "That epistemic boundary is what holds the framework together."),
    ("scene08", "s08_02", 0.40, "Twenty self-contained Lean 4 modules verify the finite-dimensional algebra, the zero point nine nine zero point zero one distinction, the Schrödinger and Robertson bounds, and the discrete probability identities with zero unproven placeholders. Five deterministic simulations check the dynamics.", "20 Lean 4 modules (0 sorry) verify the algebra; 5 simulations check dynamics."),
    ("scene08", "s08_03", 0.55, "Meanwhile, all four empirical predictions—from query-order asymmetry to option-supply mediation—remain pre-registered hypotheses awaiting real observational data.", "Hypotheses H1–H4 and the attractiveness conjecture remain empirically untested."),
    ("scene08", "s08_04", 0.55, "So the next time a simple question is met with a twenty-minute pause, you still won't know where you stand.", "Next time a simple question meets a 20-minute pause, you still won't know."),
    ("scene08", "s08_05", 1.80, "But at least you'll know why the linear algebra doesn't commute. Read the full monograph and Lean 4 proofs at r s t dot 7 4 5 4 8 2 dot x y z.", "But at least you'll know why the linear algebra doesn't commute. (rst.745482.xyz)"),
]

SHORT_FORM_BEATS: list[tuple[str, str, float, str, str]] = [
    ("sf01", "sf_01", 0.30, "When someone in a situationship won't tell you where you stand, we assume they're hiding a secret list—first choice, second choice, backup.", "In a situationship, we assume they're hiding a secret list."),
    ("sf01", "sf_02", 0.40, "Except sometimes, the list doesn't exist.", "Except sometimes, the list doesn't exist."),
    ("sf02", "sf_03", 0.25, "Instead of ranking, people split jobs. One gets the weekend photos. Another gets the two-a.m. voice notes when something goes wrong.", "One gets weekend photos. Another gets the 2 a.m. voice notes."),
    ("sf02", "sf_04", 0.40, "A third gets dinner when logistics are tight, and a fourth gets a check-in every few weeks.", "A third gets dinner & logistics. A fourth gets check-ins."),
    ("sf03", "sf_05", 0.45, "Nobody is first because nobody is doing the whole job—so who looks like number one depends on what day you ask.", "Nobody is #1 because nobody is doing the whole job."),
    ("sf04", "sf_06", 0.40, "Then someone asks, so what are we—and you stare at a typing indicator for twenty minutes, because forcing a ranking breaks the roles.", "\"So what are we?\" forces a ranking onto separate roles."),
    ("sf04", "sf_07", 0.90, "Someone actually wrote fifty-five pages of linear algebra and Lean 4 proofs about this exact pause. Full eight-minute breakdown on the channel, and at r s t dot 7 4 5 4 8 2 dot x y z.", "55 pages of math & Lean 4 proofs — full breakdown at rst.745482.xyz."),
]


def run_cmd(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return res.stdout.strip()


def probe_duration(path: Path) -> float:
    out = run_cmd([
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ])
    return float(out)


async def synth_segment(text: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text, VOICE_NAME, rate=VOICE_RATE, pitch=VOICE_PITCH)
    await comm.save(str(out_mp3))


def mp3_to_pcm_wav(mp3_path: Path, wav_path: Path) -> None:
    subprocess.run(
        [FFMPEG, "-y", "-i", str(mp3_path), "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )


def format_srt_ts(sec: float) -> str:
    ms_total = int(round(sec * 1000))
    h = ms_total // 3600000
    m = (ms_total % 3600000) // 60000
    s = (ms_total % 60000) // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_vtt_ts(sec: float) -> str:
    return format_srt_ts(sec).replace(",", ".")


def write_subtitles(entries: list[dict], srt_path: Path, vtt_path: Path) -> None:
    srt_lines, vtt_lines = [], ["WEBVTT", ""]
    for idx, e in enumerate(entries, start=1):
        s_ts, e_ts = format_srt_ts(e["start"]), format_srt_ts(e["end"])
        srt_lines.extend([str(idx), f"{s_ts} --> {e_ts}", e["caption"], ""])
        vtt_lines.extend([f"{format_vtt_ts(e['start'])} --> {format_vtt_ts(e['end'])}", e["caption"], ""])
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")


async def build_narration(
    beats: list[tuple[str, str, float, str, str]],
    prefix: str,
    out_wav: Path,
    srt_path: Path,
    vtt_path: Path,
) -> dict:
    SEG_DIR.mkdir(parents=True, exist_ok=True)
    audio_chunks: list[np.ndarray] = []
    manifest_beats: list[dict] = []
    scene_spans: dict[str, dict[str, float]] = {}
    cursor = 0.0

    # Small 0.25s lead-in silence
    lead_samples = int(0.25 * SAMPLE_RATE)
    audio_chunks.append(np.zeros(lead_samples, dtype=np.float32))
    cursor += 0.25

    for scene_id, beat_id, pause_sec, spoken, caption in beats:
        mp3_p = SEG_DIR / f"{prefix}_{beat_id}.mp3"
        wav_p = SEG_DIR / f"{prefix}_{beat_id}.wav"
        if not wav_p.exists():
            await synth_segment(spoken, mp3_p)
            mp3_to_pcm_wav(mp3_p, wav_p)
        data, sr = sf.read(str(wav_p), dtype="float32")
        assert sr == SAMPLE_RATE
        # Preserve full natural vocal decay; trim only extended dead air beyond 0.15s
        nz = np.where(np.abs(data) > 0.0005)[0]
        if len(nz) > 0:
            start_idx = max(0, int(nz[0]) - int(0.05 * sr))
            end_idx = min(len(data), int(nz[-1]) + int(0.15 * sr))
            data = data[start_idx:end_idx]

        dur = len(data) / SAMPLE_RATE
        start_t = cursor
        end_t = start_t + dur
        audio_chunks.append(data)

        pause_samples = int(round(pause_sec * SAMPLE_RATE))
        audio_chunks.append(np.zeros(pause_samples, dtype=np.float32))
        cursor = end_t + pause_sec

        manifest_beats.append({
            "scene": scene_id,
            "beat": beat_id,
            "start": round(start_t, 4),
            "end": round(end_t, 4),
            "scene_advance_end": round(cursor, 4),
            "caption": caption,
        })
        if scene_id not in scene_spans:
            scene_spans[scene_id] = {"start": round(start_t, 4), "end": round(cursor, 4)}
        else:
            scene_spans[scene_id]["end"] = round(cursor, 4)

    # Adjust first scene start to 0.0 so video starts cleanly with lead-in
    first_scene = beats[0][0]
    scene_spans[first_scene]["start"] = 0.0
    for sc in scene_spans.values():
        sc["duration"] = round(sc["end"] - sc["start"], 4)

    full = np.concatenate(audio_chunks)
    # Normalize speech peak cleanly to -1.5 dBFS (~0.84)
    peak = float(np.max(np.abs(full)))
    if peak > 0:
        full = full * (0.84 / peak)
    sf.write(str(out_wav), full, SAMPLE_RATE, subtype="PCM_16")
    write_subtitles(manifest_beats, srt_path, vtt_path)
    return {"total_duration": round(len(full) / SAMPLE_RATE, 4), "scenes": scene_spans, "beats": manifest_beats}


def generate_sfx() -> None:
    """Synthesize subtle, restrained editorial sound effects (zero external samples needed)."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    sr = SAMPLE_RATE

    # 1. Soft mechanical click for matrix updates / rank snap
    t_c = np.linspace(0, 0.055, int(sr * 0.055), endpoint=False)
    click = np.sin(2 * np.pi * 1250 * t_c) * np.exp(-t_c * 95.0) + 0.45 * np.sin(2 * np.pi * 2400 * t_c) * np.exp(-t_c * 140.0)
    click = (click / max(1e-6, np.max(np.abs(click)))) * 0.35
    sf.write(str(SFX_DIR / "click_matrix.wav"), click.astype(np.float32), sr, subtype="PCM_16")

    # 2. Restrained low-frequency cue for major mathematical reveals
    t_r = np.linspace(0, 1.4, int(sr * 1.4), endpoint=False)
    env_r = (1.0 - np.exp(-t_r * 14.0)) * np.exp(-t_r * 2.1)
    rev = (0.65 * np.sin(2 * np.pi * 110.0 * t_r) + 0.25 * np.sin(2 * np.pi * 165.0 * t_r) + 0.12 * np.sin(2 * np.pi * 220.0 * t_r)) * env_r
    rev = (rev / max(1e-6, np.max(np.abs(rev)))) * 0.32
    sf.write(str(SFX_DIR / "reveal_low.wav"), rev.astype(np.float32), sr, subtype="PCM_16")

    # 3. Subtle message poke ping (two soft damped glass tones)
    t_p = np.linspace(0, 0.42, int(sr * 0.42), endpoint=False)
    env_p1 = np.exp(-t_p * 18.0)
    env_p2 = np.where(t_p >= 0.09, np.exp(-(t_p - 0.09) * 14.0), 0.0)
    ping = 0.5 * np.sin(2 * np.pi * 740.0 * t_p) * env_p1 + 0.55 * np.sin(2 * np.pi * 987.77 * t_p) * env_p2
    ping = (ping / max(1e-6, np.max(np.abs(ping)))) * 0.30
    sf.write(str(SFX_DIR / "poke_ping.wav"), ping.astype(np.float32), sr, subtype="PCM_16")

    # 4. Soft air transition whoosh
    rng = np.random.default_rng(42)
    t_w = np.linspace(0, 0.50, int(sr * 0.50), endpoint=False)
    noise = rng.normal(0, 1, len(t_w))
    b, a = butter(3, 950 / (0.5 * sr), btype="low")
    filtered = filtfilt(b, a, noise)
    env_w = np.sin(np.pi * t_w / 0.50) ** 1.8
    whoosh = filtered * env_w
    whoosh = (whoosh / max(1e-6, np.max(np.abs(whoosh)))) * 0.20
    sf.write(str(SFX_DIR / "whoosh_soft.wav"), whoosh.astype(np.float32), sr, subtype="PCM_16")


def generate_ambient_music(duration_sec: float, out_wav: Path, seed: int = 101) -> None:
    """Synthesize a warm, restrained D-minor-9 ambient documentary bed using bounded low RAM."""
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    sr = SAMPLE_RATE
    total_samples = max(1, int(duration_sec * sr))

    # Slow 8-second chord progression: Dm9 -> Bbmaj7 -> Gm9 -> Asus4
    chords = [
        [146.83, 220.00, 261.63, 329.63],  # D3, A3, C4, E4
        [116.54, 174.61, 220.00, 293.66],  # Bb2, F3, A3, D4
        [98.00,  174.61, 233.08, 293.66],  # G2, F3, Bb3, D4
        [110.00, 164.81, 220.00, 293.66],  # A2, E3, A3, D4
    ]
    chord_len = 8.0
    sig = np.zeros(total_samples, dtype=np.float32)

    for idx in range(int(np.ceil(duration_sec / chord_len)) + 1):
        c_freqs = chords[idx % len(chords)]
        s0 = int(idx * chord_len * sr)
        s1 = min(total_samples, int((idx + 1) * chord_len * sr))
        if s0 >= total_samples:
            break
        tc = (np.arange(s1 - s0, dtype=np.float32) / sr)
        w = (np.sin(np.pi * np.clip(tc / chord_len, 0.0, 1.0)) ** 0.75).astype(np.float32)
        bar = np.zeros(s1 - s0, dtype=np.float32)
        for f in c_freqs:
            bar += np.float32(0.25) * np.sin(np.float32(2.0 * np.pi * f) * tc)
            bar += np.float32(0.08) * np.sin(np.float32(2.0 * np.pi * (f * 1.002)) * tc)
        bar += np.float32(0.30) * np.sin(np.float32(2.0 * np.pi * (c_freqs[0] * 0.5)) * tc)
        pulse = np.float32(0.85) + np.float32(0.15) * np.sin(np.float32(2.0 * np.pi * 0.25) * tc)
        sig[s0:s1] += bar * w * pulse

    # Single-pass causal + anti-causal low-pass in float32 using lfilter avoids 200MB+ float64 bursts
    from scipy.signal import lfilter
    b, a = butter(4, 750 / (0.5 * sr), btype="low")
    b32, a32 = b.astype(np.float32), a.astype(np.float32)
    sig[:] = lfilter(b32, a32, sig)
    sig[::-1] = lfilter(b32, a32, sig[::-1])

    fade_in = min(total_samples, int(1.5 * sr))
    fade_out = min(total_samples, int(2.5 * sr))
    sig[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    sig[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

    peak = float(np.max(np.abs(sig)))
    sig *= np.float32(0.14 / max(1e-6, peak))
    sf.write(str(out_wav), sig, sr, subtype="PCM_16")


def mix_audio_master(
    narration_wav: Path,
    music_wav: Path,
    sfx_events: list[tuple[float, str, float]],
    out_master_wav: Path,
) -> None:
    """Stream-mix narration, envelope-ducked music, and timed SFX in <50MB RAM."""
    with sf.SoundFile(str(narration_wav)) as nf:
        sr = nf.samplerate
        n = nf.frames
        # Compute 100 Hz speech energy envelope in streaming blocks (~220 KB total for 9 min)
        hop = max(1, sr // 100)
        n_frames = (n + hop - 1) // hop
        env = np.zeros(n_frames, dtype=np.float32)
        chunk_frames = hop * 500
        pos = 0
        nf.seek(0)
        while pos < n:
            blk = nf.read(min(chunk_frames, n - pos), dtype="float32", always_2d=False)
            if blk.ndim > 1:
                blk = blk[:, 0]
            f_start = pos // hop
            n_full = len(blk) // hop
            if n_full > 0:
                env[f_start : f_start + n_full] = np.mean(np.abs(blk[: n_full * hop].reshape(n_full, hop)), axis=1)
            rem = len(blk) - n_full * hop
            if rem > 0 and (f_start + n_full) < n_frames:
                env[f_start + n_full] = float(np.mean(np.abs(blk[n_full * hop :])))
            pos += len(blk)

    # Smooth 0.35s activity window and 3 Hz gain transition on tiny 100 Hz array
    win_f = max(1, int(round(0.35 * (sr / hop))))
    kernel = np.ones(win_f, dtype=np.float32) / float(win_f)
    speech_energy = np.convolve(env, kernel, mode="same")
    duck_env = np.where(speech_energy > 0.015, 0.38, 0.90).astype(np.float64)
    b, a = butter(2, 3.0 / (0.5 * (sr / hop)), btype="low")
    duck_env = np.clip(filtfilt(b, a, duck_env), 0.35, 0.95).astype(np.float32)

    sfx_loaded: list[tuple[int, np.ndarray, float]] = []
    for t_sec, sfx_name, gain in sfx_events:
        sfx_path = SFX_DIR / sfx_name
        if not sfx_path.exists():
            continue
        s_data, _ = sf.read(str(sfx_path), dtype="float32")
        if s_data.ndim > 1:
            s_data = s_data[:, 0]
        sfx_loaded.append((int(round(t_sec * sr)), s_data, float(gain)))

    roll_samples = int(0.012 * sr)
    blk_size = sr * 4  # 4-second blocks (~3 MB total working set)

    def _stream_blocks(scale: float):
        with sf.SoundFile(str(narration_wav)) as nf, sf.SoundFile(str(music_wav)) as mf:
            # Prime right-channel delay tail with last roll_samples of music cleanly
            mf_len = mf.frames
            prev_tail = np.zeros(roll_samples, dtype=np.float32)
            if mf_len >= roll_samples and n >= mf_len:
                mf.seek(mf_len - roll_samples)
                prev_tail = mf.read(roll_samples, dtype="float32", always_2d=False).astype(np.float32)
                if prev_tail.ndim > 1:
                    prev_tail = prev_tail[:, 0]
                mf.seek(0)

            pos = 0
            while pos < n:
                take = min(blk_size, n - pos)
                narr_blk = nf.read(take, dtype="float32", always_2d=False)
                if narr_blk.ndim > 1:
                    narr_blk = narr_blk[:, 0]
                mus_blk = mf.read(take, dtype="float32", always_2d=False)
                if mus_blk.ndim > 1:
                    mus_blk = mus_blk[:, 0]
                if len(mus_blk) < take:
                    mus_blk = np.pad(mus_blk, (0, take - len(mus_blk)))

                if roll_samples > 0 and roll_samples <= take:
                    mus_r = np.concatenate([prev_tail, mus_blk[:-roll_samples]])
                    prev_tail = mus_blk[-roll_samples:].copy()
                else:
                    mus_r = mus_blk

                idx_sample = np.arange(pos, pos + take, dtype=np.float32) / float(hop)
                duck_blk = np.interp(idx_sample, np.arange(n_frames, dtype=np.float32), duck_env).astype(np.float32)

                sfx_blk = np.zeros(take, dtype=np.float32)
                for s_pos, s_data, gain in sfx_loaded:
                    ov_lo = max(pos, s_pos)
                    ov_hi = min(pos + take, s_pos + len(s_data))
                    if ov_lo < ov_hi:
                        sfx_blk[ov_lo - pos : ov_hi - pos] += np.float32(gain) * s_data[ov_lo - s_pos : ov_hi - s_pos]

                common = narr_blk * np.float32(0.92) + sfx_blk * np.float32(0.70)
                left = (common + mus_blk * duck_blk * np.float32(0.65)) * np.float32(scale)
                right = (common + mus_r * duck_blk * np.float32(0.65)) * np.float32(scale)
                yield np.stack([left, right], axis=1)
                pos += take

    peak = 0.0
    for st in _stream_blocks(1.0):
        peak = max(peak, float(np.max(np.abs(st))))
    scale = (0.92 / peak) if peak > 0.92 else 1.0

    with sf.SoundFile(str(out_master_wav), "w", samplerate=sr, channels=2, subtype="PCM_16") as out_f:
        for st in _stream_blocks(scale):
            out_f.write(st)


async def main_async() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    generate_sfx()

    print("Synthesizing long-form narration via edge-tts...")
    lf_manifest = await build_narration(
        LONG_FORM_BEATS,
        "lf",
        AUDIO_DIR / "long_form_narration.wav",
        EXPORTS_DIR / "rst-long-form.srt",
        EXPORTS_DIR / "rst-long-form.vtt",
    )
    print(f"Long-form narration duration: {lf_manifest['total_duration']:.2f}s")

    print("Synthesizing short-form narration via edge-tts...")
    sf_manifest = await build_narration(
        SHORT_FORM_BEATS,
        "sf",
        AUDIO_DIR / "short_form_narration.wav",
        EXPORTS_DIR / "rst-short-form.srt",
        EXPORTS_DIR / "rst-short-form.vtt",
    )
    print(f"Short-form narration duration: {sf_manifest['total_duration']:.2f}s")

    manifest = {"long_form": lf_manifest, "short_form": sf_manifest}
    (AUDIO_DIR / "timing_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    generate_ambient_music(lf_manifest["total_duration"], MUSIC_DIR / "rst_ambient_long.wav")
    generate_ambient_music(sf_manifest["total_duration"], MUSIC_DIR / "rst_ambient_short.wav")

    # Timed subtle SFX cues derived from actual beat timestamps
    lf_beat_map = {b["beat"]: b for b in lf_manifest["beats"]}
    lf_sfx = [
        (lf_beat_map["s01_07"]["start"], "poke_ping.wav", 0.55),
        (lf_beat_map["s02_01"]["start"], "whoosh_soft.wav", 0.50),
        (lf_beat_map["s03_01"]["start"], "click_matrix.wav", 0.55),
        (lf_beat_map["s03_06"]["start"], "click_matrix.wav", 0.45),
        (lf_beat_map["s03_07"]["start"], "click_matrix.wav", 0.45),
        (lf_beat_map["s04_05"]["start"], "reveal_low.wav", 0.65),
        (lf_beat_map["s05_01"]["start"], "whoosh_soft.wav", 0.55),
        (lf_beat_map["s05_07"]["start"], "reveal_low.wav", 0.70),
        (lf_beat_map["s06_02"]["start"], "poke_ping.wav", 0.60),
        (lf_beat_map["s06_06"]["start"], "click_matrix.wav", 0.50),
        (lf_beat_map["s07_01"]["start"], "whoosh_soft.wav", 0.50),
        (lf_beat_map["s08_05"]["start"], "reveal_low.wav", 0.65),
    ]
    mix_audio_master(
        AUDIO_DIR / "long_form_narration.wav",
        MUSIC_DIR / "rst_ambient_long.wav",
        lf_sfx,
        AUDIO_DIR / "long_form_master.wav",
    )

    sf_beat_map = {b["beat"]: b for b in sf_manifest["beats"]}
    sf_sfx = [
        (0.05, "poke_ping.wav", 0.45),
        (sf_beat_map["sf_03"]["start"], "click_matrix.wav", 0.50),
        (sf_beat_map["sf_04"]["start"], "click_matrix.wav", 0.45),
        (sf_beat_map["sf_05"]["start"], "whoosh_soft.wav", 0.45),
        (sf_beat_map["sf_06"]["start"], "poke_ping.wav", 0.55),
        (sf_beat_map["sf_07"]["start"], "reveal_low.wav", 0.60),
    ]
    mix_audio_master(
        AUDIO_DIR / "short_form_narration.wav",
        MUSIC_DIR / "rst_ambient_short.wav",
        sf_sfx,
        AUDIO_DIR / "short_form_master.wav",
    )
    print("Audio mastering complete.")


if __name__ == "__main__":
    asyncio.run(main_async())
