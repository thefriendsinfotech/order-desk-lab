"""Retrieve the matching portfolio assets. Existing files are verified in place."""
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

BASE = "https://thefriendsinfotech.com/portfolio/collection/"
FILES = {
    "01-Rillwood-checkout.html": "60b680823e936b68cfb9fa712c0b88be45f41dd7154a30ed00cd76190532b338",
    "01-Rillwood-data.js": "0fd3167164cfae0ef86fc472d72821cf94c7f06af76cbc5976723cb91624c72b",
    "01-Rillwood-item.html": "cfcfb10c5517b0735d1841904e68ce8eccc45b36ffe01c70cbe411a6e4bbf964",
    "01-Rillwood-order.html": "a0d94048629c20a9b2fca19739acb29f4de9af5038c9920cf7c707d2db6cc103",
    "01-Rillwood-studio.html": "268fd8a855f5a206f1216a0f2c74704af64eaf9d9620189413d8c9f004229084",
    "01-Rillwood-theme.css": "69d61c8c700e333e334cd4b66839e5d670485b02c27c980c331a224744edc9fc",
    "01-Rillwood.html": "a79a0304cf9883028820661c10b04ab0c70bfcef5a97f095222489e30994726e",
    "02-OrisVale-checkout.html": "2784ac7fd6093919af2dd719d478ff50969a38a625fc3a4303719614526d4f3d",
    "02-OrisVale-data.js": "633bcc7f74ec77d2a56c42c6b68d250aca291aec58da2c7e1f8556a4aeec9685",
    "02-OrisVale-item.html": "aded793ba9f7f31c70c70f0405c2556ed253517a2b0062fe3d8ca678577074e8",
    "02-OrisVale-order.html": "b6ff228554fb84c03b4cf7ae0f5435ec7631ea5289c272e26fd7274f2df058c7",
    "02-OrisVale-studio.html": "6fa001c370728263a9826d2aadc45d9cd964362cdc7bc74b2379be15ff1b3e19",
    "02-OrisVale-theme.css": "5b6a4fcd82e7efc23e6589cba6b7a2dff34b29f0e477c92a3228aa6367a72dc2",
    "02-OrisVale.html": "bc84a18a7f4e64df2aa120ffd14bf1e85d6aad5f1413c71d815fb14ec0b009c3",
    "03-PurlParade-checkout.html": "2bcc3f018ec606d81641ccb4df07ba74506fa0220907fd340ab3a6d944706ecc",
    "03-PurlParade-data.js": "959aec0ce2e96ce07f8b4933299db997eeb2945439388daa58a28057cdb91cab",
    "03-PurlParade-item.html": "001ee5dd062a218584e3022c0c538fd490d31684b9417c38a143ce15af32aa9f",
    "03-PurlParade-order.html": "f054a82dc7e235ab54e3180ec502a6bb9cd90eaa0844ae59f7f29230cd571e04",
    "03-PurlParade-studio.html": "244eb369b87b61bd718260082519c06d747bc345122257fb3204734d851a232e",
    "03-PurlParade-theme.css": "0c1b7e7b2832fea6a18a4e1e60c5fb35551d01bfd59cece14148f4e19be2c301",
    "03-PurlParade.html": "a1df0b99aab84a028cf406bbbec31e34b909ecf9323819aa863b72006cba32ad",
    "05-LapZero-checkout.html": "d6b6842515d2a3877a6fe922c4c9eeb92d6e77e7df51a1f7a6a9b5263ac39cd2",
    "05-LapZero-data.js": "49cd1038898ccd337a8fe1bfd81024adebfd837abce3a35343d93b842cb1943b",
    "05-LapZero-item.html": "19f306b2082c7c0603ca26bce2d80530d4628de2c47b94c446e6b76b28a2a9b6",
    "05-LapZero-order.html": "887c351f3e8a1d52ab5025762bc631dba12caff8d25c0b22da76d2cffebc332d",
    "05-LapZero-studio.html": "ac2f9882cb9d68a76601919763956daf7fd1b4a0f740cf5ede8e0d6d3dbdae89",
    "05-LapZero-theme.css": "55194253715576b96cfec727f5db16b0328abedd3a57e3b605d8fbf1688e062e",
    "05-LapZero.html": "620bef236f89301c3d285b7e2e1de57bfcf8570209c6ed0db915cc3b49a2c66b",
    "06-OroFold-checkout.html": "ed86fd89ad099649528cd8b5dddddbe4b37f7f8b963f7ef2ad4f6bc859cd45a7",
    "06-OroFold-data.js": "542d0a679f38cae778d24679bea4564604bd2ff2b3bb5928d24b29e0e648746d",
    "06-OroFold-item.html": "51dbfef7061be1e0de1964a407dcb48f2067df6e9e42b90a636b9c71695d9678",
    "06-OroFold-order.html": "56bf441b681ef9c55c6ab6307ef0282a7b7fae5eabd55745679fc0c791395d9e",
    "06-OroFold-studio.html": "4fa277dce60bcac7de682f6ad3bb5dd57334d797baac7af158fb67925cff8bd2",
    "06-OroFold-theme.css": "a05ea9a8a25ca77994df8b12bf37dbd855a8e11284145275ba46b987984af0c9",
    "06-OroFold.html": "53bef1ee17eaf30d344602fd88e6f4c71fb7f891a0e25866353df3237ca90191",
    "09-LowCurrent-checkout.html": "de641cb7888f7199bdbe1c982de944f80440affbea64e1beabce466eee9890d1",
    "09-LowCurrent-data.js": "74e62fff972133ae2d3cbe232efe4f951e9b1f0f7d879731714e3e55830ef684",
    "09-LowCurrent-item.html": "f3a4d66c54f9b38d4743a63d764db04330f5c384624da20ec2c9f1dfea8b26bf",
    "09-LowCurrent-order.html": "0430ce322fd3b4b9ebef64272c74f7a93c208553883103d4f9d07d952b560702",
    "09-LowCurrent-studio.html": "994db9f58ed23e2a20ac762447487656ee517b6920b705e6c32cf0540450f497",
    "09-LowCurrent-theme.css": "2174d3b401d995ce635e8c4e58114aff55235c942df6847e0037bd8e005913b6",
    "09-LowCurrent.html": "f320a1ee18eb4faac36c4519881d1380e0f54c7f8dd5241406effcf97dc3cb0e",
    "10-PineLatitude-cabin.html": "777a1430fb014cc644ef502ae0fbece6f65ea17424974e8992dd2ac402e73d38",
    "10-PineLatitude-calendar.html": "6e99d89f2b53675bbc4a2d2be4b7084b58b8f806942cc5b7b83be3023b8286dc",
    "10-PineLatitude-plan.html": "6c449964aa6a96ad5838b1f34ad6bd08f0a01a39844eb661ceade619f187c2aa",
    "10-PineLatitude-review.html": "74550ed1eb2c8f2b3ae77b1d27f7b2a3804c125cab04a9a29aafa310791557c1",
    "10-PineLatitude.html": "95ce1cc874cfec7ab246c92fc5566ebd0be77d4d98237438cf613b8ecc3f97ce",
    "20-DialNine-checkout.html": "963cd080c800fff1cddce40f4cb5485503fd7553a39fe6e825ddcce94aa05f43",
    "20-DialNine-data.js": "ab06e023d1e2efb76c867338035f4d8831af3f541c35d652f671ef595e319fb3",
    "20-DialNine-item.html": "da7fc51b8ca12702bfb7788bdb6f50eedc2049bf9a54b4ee2422a49363c5c64c",
    "20-DialNine-order.html": "113353bba68d136a27ec62f6745175fe2b7d43a96bc9cbe301c8c1f4c227bc4d",
    "20-DialNine-studio.html": "bce9e943b1500572ed457e2a51f36323138b9b194ec0e9088246e465c9be587f",
    "20-DialNine-theme.css": "640f507a4e7ba3edd4e4d7a714c69d664c75394fcca41b441eb62ebe618f270a",
    "20-DialNine.html": "dd30feb203f3621330242844b1671a7e847e7cbc8ae98c394ea5a0742ae05652",
    "22-GardenIndex-checkout.html": "cfaa6cbf8de8245a7a98a27d1df335197c3b2f32ffd3b6e0bbd675958f936981",
    "22-GardenIndex-data.js": "427dd2fa13858013d407a6f5596e11f0ee7bf2fca35322fbf496726ad898e8eb",
    "22-GardenIndex-item.html": "f59b8418e682709580a845fd6b092202adb639c8526ef9e5d35378f6331886ad",
    "22-GardenIndex-order.html": "11e2400eeb2fdf66d6ecaed670ed2ab7142820a47369079381351c7d2a684e71",
    "22-GardenIndex-studio.html": "a73f5e08abde248f33f171d50cb04ecaedf2b32393eea8e87ba1e89298f32322",
    "22-GardenIndex-theme.css": "a03b60d1463ccaf75e4f26c87aa8e799d8fab0699dca66965cc5fb54a81536c6",
    "22-GardenIndex.html": "9c8fb3e761f449fb1403bbdd3c1232873c9c4330accd88dee92e59b6071392b8",
    "23-ScoopsClub-checkout.html": "99f20d5df6dc2d450276117fc22088cce50cce4acf08a207cba9606b02f97b86",
    "23-ScoopsClub-data.js": "9609b5eda139dee1a9176526787c5a91170a681333d0777817992d83c36939a4",
    "23-ScoopsClub-item.html": "b4ed8b1dfa71518ac7296cde3fa0a7da97d473de4253aeeda26866bb201a70b4",
    "23-ScoopsClub-order.html": "c93b60e6383fbb90761ae8d76933920ea500b81c88437cf8e0a311a9d4b3d8eb",
    "23-ScoopsClub-studio.html": "2897bb2a6c917e29de210ce05b3967e53f34bf664c1828cbb46c5885422040e2",
    "23-ScoopsClub-theme.css": "d1f57e06ad2eddd4a15bf3b5b32525237f9d16be43a0194be03fce9b552f1e0e",
    "23-ScoopsClub.html": "efe1d65f7db66a5a8161e42f611ed4f6f6bd24066dbfa488e877c9f025f3159d",
    "alpine.css": "f82af5be3730f053707d6d5d49f381e6b654d59e092edcba054899348648c837",
    "alpine.webp": "79bd2725becd913e9b8c8c41101f2e83555c86ac9d69de84057d85ebcb54e3b3",
    "pine-cover.jpg": "7a43fe4000bdccd7ca6c0110256fe7b66a5d28577d0bacb043908464c3f1b9b1",
    "store.css": "d41f3adfd2fc1c25179f1ada93007319d5383515d65d2e9e5c036a70468aff57"
}
def get_file(name):
    out = Path(__file__).parent / "public" / name
    if out.exists():
        data = out.read_bytes()
    else:
        with urlopen(BASE + name, timeout=45) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != FILES[name]:
        raise ValueError("Version mismatch for " + name)
    if not out.exists():
        with out.open("xb") as stream:
            stream.write(data)

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(get_file, FILES))
    print("Verified", len(FILES), "public portfolio assets")
