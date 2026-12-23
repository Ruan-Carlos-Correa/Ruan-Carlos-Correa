# o espelho do Ubuntu às vezes trava: limite de tempo e até 4 tentativas
for i in 1 2 3 4; do
  sudo timeout -k 5 100 sh -c 'apt-get update -qq && apt-get install -yqq ffmpeg' && exit 0
  echo "tentativa $i falhou"
  sudo dpkg --configure -a
done
exit 1
