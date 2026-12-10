import io
import wave


def combine_wav_files(wav_parts):
    """Combine WAV byte strings that share the same audio format."""
    if not wav_parts:
        raise ValueError("No audio segments were provided.")

    output = io.BytesIO()
    params = None
    frames = []

    for part in wav_parts:
        try:
            with wave.open(io.BytesIO(part), "rb") as wav:
                current = wav.getparams()
                if params is None:
                    params = current
                elif (
                    current.nchannels,
                    current.sampwidth,
                    current.framerate,
                    current.comptype,
                ) != (
                    params.nchannels,
                    params.sampwidth,
                    params.framerate,
                    params.comptype,
                ):
                    raise ValueError("Audio segments have incompatible WAV formats.")
                frames.append(wav.readframes(wav.getnframes()))
        except (wave.Error, EOFError) as exc:
            raise ValueError("An audio segment is not a valid WAV file.") from exc

    with wave.open(output, "wb") as merged:
        merged.setnchannels(params.nchannels)
        merged.setsampwidth(params.sampwidth)
        merged.setframerate(params.framerate)
        merged.setcomptype(params.comptype, params.compname)
        for frame_data in frames:
            merged.writeframesraw(frame_data)

    return output.getvalue()


def wav_to_mp3(wav_bytes):
    """Convert WAV bytes to MP3; requires pydub and FFmpeg."""
    try:
        from pydub import AudioSegment

        audio = AudioSegment.from_wav(io.BytesIO(wav_bytes))
        target = io.BytesIO()
        audio.export(target, format="mp3", bitrate="192k")
        return target.getvalue()
    except Exception as exc:
        raise RuntimeError(
            "MP3 conversion requires pydub and an FFmpeg installation."
        ) from exc
