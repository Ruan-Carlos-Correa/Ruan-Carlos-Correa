# ffmpeg pronto, com versão fixa e conferida; o apt fica de reserva porque o espelho do Ubuntu às vezes trava
URL=https://github.com/BtbN/FFmpeg-Builds/releases/download/autobuild-2026-11-30-12-45/ffmpeg-n8.1.3-1018-g945159fc5b-linux64-gpl-8.1.tar.xz
if curl -fsSL --retry 4 --retry-all-errors --max-time 120 -o /tmp/ffmpeg.tar.xz "$URL" && echo "3bd3f0fbc19de29dc1ab395ca8539cd4f202d6a95be6a7ff7a8e2ddb966f92da  /tmp/ffmpeg.tar.xz" | sha256sum -c -; then
  sudo tar -xJf /tmp/ffmpeg.tar.xz -C /usr/local --strip-components=1 --wildcards '*/bin/ffmpeg'
else
  sudo timeout -k 5 300 sh -c 'apt-get update -qq && apt-get install -yqq ffmpeg'
fi
ffmpeg -hide_banner -encoders | grep libsvtav1
