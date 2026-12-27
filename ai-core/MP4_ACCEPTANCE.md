# MP4 acceptance gate

A generated file is not considered a successful MP4 merely because FFmpeg
returned a path. `validate_real_mp4` requires a non-empty file and inspects
its video stream, dimensions, duration, size, codec, and frame count where
FFprobe reports it. The report identifies local FFprobe as the verifier.

Unit tests mock FFprobe only to test the contract. A production acceptance
claim still requires running this validator against the actual MP4 emitted by
the neural generation pipeline, with the real local FFprobe binary. This gate
does not claim that a mocked test creates or verifies a real generated video.
