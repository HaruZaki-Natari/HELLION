# HELLION

![HELLION — Crimson Awakening](assets/branding/hellion-banner.png)

**0.1 · Crimson Awakening · Android / ARM64 · Early access**

แอปรันโปรแกรมและเกม Windows บน Android ด้วยเอนจินจริงจาก **Winlator Ludashi** ไม่ใช่เว็บเดโม ไม่ใช่แอปรีโมต และไม่ใช่การเอา APK สองตัวมาต่อกัน

## ดาวน์โหลด

ใช้ APK และ SHA-256 จาก [Releases](../../releases) ของ `HaruZaki-Natari/HELLION` เท่านั้น รุ่น 0.1 เป็น **prerelease** ที่ยังไม่มีผลทดสอบเกม/FPS บนเครื่องจริง ไม่รับประกันว่าแรงที่สุดหรือรองรับทุกเกม

## มีอะไรใน 0.1

- เอนจิน Wine/Proton, Box64/FEX และระบบคอนเทนเนอร์จาก Ludashi จริง พร้อมคอมโพเนนต์ที่ฐาน upstream จัดเตรียมไว้
- Frame generation: **ZeroFG / WFG / LSFG** ตามความสามารถของ renderer เดิม เปิดและตั้งค่าแยกต่อเกมหรือคอนเทนเนอร์ได้
- **LSFG ต้องนำเข้า `Lossless.dll` ที่รองรับจากสำเนาที่คุณมีสิทธิ์ใช้งานเอง** ไม่มี DLL หรือสิทธิ์ใช้งาน Lossless Scaling แถมมา
- คลังเกม ควบคุมจอย การตั้งค่ารายเกม ร้านค้า Steam / GOG / Epic / itch.io การจัดการคอมโพเนนต์และเซฟที่สืบทอดจาก Ludashi
- ไอคอนจอยมีเขาปีศาจที่ออกแบบใหม่ ไม่คัดลอกโลโก้ GameHub และหน้า Runtime Arsenal ในคลังเกม
- ตัวเลือกธีมเดิมตอนเปิดแอปครั้งแรกได้รับการออกแบบใหม่พร้อมตัวอย่างหน้าตาจริง: **CRIMSON** แดง–ดำ, **OBSIDIAN** ดำ–เงินไม่มีแดง และ **MIDNIGHT OLED** ดำสนิท พร้อมสีอื่น/ธีมกำหนดเอง บันทึกตัวเลือกไว้และเปลี่ยนภายหลังได้ใน Settings → Appearance
- โปรไฟล์ **WARDEN / RIFT / INFERNO** ในแท็บ Video ของเกมและคอนเทนเนอร์ ผูกกับค่ารันจริง ไม่แตะการโอเวอร์คล็อก ไม่เลือกไดรเวอร์แทนอุปกรณ์ และไม่แอบเปิด Framegen
- package แยก `io.hellion.gaming` และ signing identity ของ HELLION เอง ไม่ติดตั้งทับ Winlator/BannerHub

### ขอบเขตการรวมกับ BannerHub 3.8.1

ตรวจสอบ BannerHub รุ่น **3.8.1** ตามคำขอแล้ว ใช้แนวทางคลังรวม/คอมโพเนนต์/การตั้งค่ารายเกม แต่ **ยังไม่ได้รวมเอนจิน GameHub, `libGameScopeVK.so`, Amazon store หรือเฟรมเจนของ BannerHub** โครงการนั้นเป็นระบบ patch บน GameHub และไม่พบใบอนุญาตใน metadata ของ repository ณ วันที่ตรวจสอบ จึงไม่คัดลอก smali, APK, library ปิด หรือคีย์ทดสอบจากโครงการนั้นมาแจก

อย่าสับสนว่า UI ที่มีชื่อระบบเท่ากับนำเอนจินเหล่านั้นมารวมแล้ว รายละเอียดแหล่งที่มาและรายการที่ยังไม่รองรับอยู่ใน [UPSTREAM](docs/UPSTREAM.md) ฟีเจอร์ร้านค้าข้างต้นมาจาก Ludashi ไม่ใช่โค้ด BannerHub

## เริ่มใช้งาน

1. Android 9 ขึ้นไปและ CPU ARM64; การรองรับ Vulkan/ไดรเวอร์ขึ้นกับ GPU
2. ติดตั้ง APK แล้วรอระบบแตก runtime ให้เสร็จ ควรมีพื้นที่ว่างหลาย GB
3. สร้างคอนเทนเนอร์ เลือก runtime และไดรเวอร์ที่อุปกรณ์รองรับ
4. เก็บ **ทั้งโฟลเดอร์เกมที่คุณมีสิทธิ์ใช้งาน** ไว้ในไดรฟ์ที่เชื่อมกับคอนเทนเนอร์ ไม่ใช่ย้ายแค่ `.exe` ติดตั้งผ่านตัวจัดการไฟล์/เดสก์ท็อป Windows และเพิ่ม shortcut เข้าคลัง
5. เปิดการตั้งค่าเกม → **Video → HELLION Quick Tuning** เริ่มจาก WARDEN หรือ RIFT; INFERNO ลดความละเอียดเหลือ 540p และอาจทำให้บางเกมเข้ากันได้น้อยลง
6. เปิด Framegen แยกในแท็บ Video เฉพาะ renderer ที่รองรับ หากเลือก LSFG ให้นำเข้า DLL ของคุณเองก่อน

โปรไฟล์รายเกมบันทึกทันทีหลังยืนยัน โปรไฟล์คอนเทนเนอร์ต้องกด Save และไม่ทับค่ารายเกมที่แยกไว้ เฟรมที่สร้างเพิ่มไม่ใช่ FPS ประมวลผลเกมและไม่ลด input latency โดยอัตโนมัติ ไม่มีการข้าม DRM/anti-cheat และไม่มีเกมแถมมา

## Build / ตรวจสอบ

อ่าน [BUILDING](docs/BUILDING.md) และ [รายการทดสอบเครื่องจริง](docs/TESTING.md)

```sh
python3 tools/test_hellion.py
bash gradlew assembleDebug
```

GitHub Actions ทดสอบ policy/ทรัพยากรของ HELLION, native WFG/LSFG และ native X11 ก่อน build APK เต็ม มีการตรวจ signature, package และ runtime ที่แพ็กมา **ไม่ใช่ผลทดสอบ FPS หรือการเปิดเกมจริง** ชุด Robolectric upstream ทั้งหมดยังไม่ได้เปิดใช้ เพราะ workflow ต้นทางระบุว่ามี test drift

## License / เครดิต

นี่คือ **modified fork** ของ [StevenMXZ/Winlator-Ludashi](https://github.com/StevenMXZ/Winlator-Ludashi), base commit `cf86c56312500e6a0a1bdc68db803c43a38917e6` (branch `5.0`, version name 5.1) เริ่มปรับแต่ง HELLION **2026-12-30** ซอร์สและการแก้ไขแจกภายใต้ [GPL-3.0](LICENSE) คง [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.txt) และ [README ต้นทาง](docs/UPSTREAM_README.md)

ขอบคุณ StevenMXZ, ผู้พัฒนา Winlator/BrunoSX/Pipetto-crypto, Wine/Proton, ptitSeb/Box64, FEX, Mesa, DXVK, VKD3D, Eden/ผู้พัฒนา LSFG และผู้ร่วมพัฒนาทุกโครงการ รายละเอียดคอมโพเนนต์/ใบอนุญาตสืบทอดตาม notices เดิม HELLION ไม่เกี่ยวข้องกับหรือได้รับการรับรองจาก GameHub, BannerHub หรือผู้ผลิต GPU
