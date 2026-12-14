// Call the installed AnyAudio mix engine at 32-bit float resolution. The standard
// CLI emits 16-bit PCM, so use its original audio functions before the final dither.
import { readFile,writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
const [root,dir,...stems]=process.argv.slice(2)
const lib=async file=>import(pathToFileURL(join(root,'src','audio',file)))
const {parseWav,encodeWav,peakOf}=await lib('wav.js')
const {sumTracks}=await lib('mix.js')
let mix=null
for(const name of stems){
  const src=parseWav(await readFile(join(dir,name+'.wav')))
  if(src.sampleRate!==48000||src.channels.length!==2)throw new Error(name+' format')
  if(mix && mix[0].length!==src.frames)throw new Error(name+' timebase')
  mix=mix ? sumTracks([mix,src.channels]) : src.channels
}
console.log('AnyAudio stereo sum',stems.length,'stems,',mix[0].length,'frames, peak',peakOf(mix))
await writeFile(join(dir,'bus.wav'),encodeWav({channels:mix,sampleRate:48000,bitDepth:32}))
