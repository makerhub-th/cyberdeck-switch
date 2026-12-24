# ทำ Nintendo Switch เป็น Cyberdeck

MakerHub · 24 ธ.ค. 2569 · เขียนจากเครื่องที่ทำจริงเมื่อ 8–13 ธ.ค. 2569

เปลี่ยน Switch รุ่นแรกมือสองเป็นคอมพิวเตอร์ Linux พกพา มีจอสัมผัส คีย์บอร์ดบลูทูธ พิมพ์ไทยได้ และรัน Claude Code ได้ ระบบเกมเดิมยังอยู่ในเครื่อง เพราะ Linux อยู่บน microSD

![เครื่องจริง: Switch รัน Kubuntu คู่กับคีย์บอร์ดบลูทูธ JOMAA](docs/images/device.jpg)

*เครื่องจริง: Switch รัน Kubuntu คู่กับคีย์บอร์ดบลูทูธ JOMAA*

## 1. เตรียมของ

| ของ | รายละเอียด |
|---|---|
| Switch V1 ที่ยังไม่ปิดช่องโหว่ | รุ่น HAC-001 เครื่องต้นแบบเป็นมือสอง ประกาศขาย 3,490 บาท ดูวิธีเลือกในข้อ 2 |
| microSD | ขั้นต่ำ 16 GB แนะนำ 128 GB ระดับ U3 ขึ้นไป (เครื่องต้นแบบใช้ 128 GB) |
| RCM jig | ซื้อสำเร็จรูปสะดวกสุด ราคาที่เจอ 65–95 บาท |
| สาย USB-C และคอมพิวเตอร์ | สายต้องส่งข้อมูลได้ คำสั่งในเล่มนี้ใช้กับ Ubuntu |
| คีย์บอร์ดบลูทูธ | JOMAA Mini 195 × 85 มม. ราคาที่เจอ 688 บาท เลือกแบบมีแถวตัวเลข เพราะภาษาไทยต้องใช้ |
| เครื่องพิมพ์ 3D | เคสใช้ ASA ราว 112 กรัม พิมพ์ราว 3 ชม. 20 นาที |

## 2. เลือกเครื่องให้ถูก

- ซื้อเฉพาะ **V1 (HAC-001) ที่ยังไม่ปิดช่องโหว่** ส่วน V2, Lite และ OLED ต้องติด modchip
- ตรวจซีเรียลกับตารางของชุมชนก่อนซื้อ เครื่องต้นแบบขึ้นต้น `XAJ7000…` ซึ่งอยู่ช่วงต่ำกว่า `XAJ7004…`
- ซีเรียลเป็นเพียงการคัดกรอง ผลที่แน่นอนคือยิง Hekate แล้วขึ้นจอ ถ้าทำได้ให้ลองที่ร้าน
- ตรวจจอ ทัช แบต Wi-Fi ช่อง microSD และรางขวาด้วย

## 3. เข้า RCM และยิง Hekate

RCM คือโหมดที่ให้คอมส่งโปรแกรมบูตเข้าเครื่อง Hekate คือเมนูที่ใช้สำรองข้อมูล แบ่งการ์ด และเปิด Linux

### เตรียมคอมพิวเตอร์ (ครั้งแรกครั้งเดียว)

โหลด Hekate จาก `github.com/CTCaer/hekate/releases` (ต้อง 6.0.6 ขึ้นไป เครื่องต้นแบบใช้ 6.5.5) แล้วแตก zip เก็บไว้ และคัดลอกไฟล์ `hekate_ctcaer_X.X.X.bin` ไปเป็น `~/hekate.bin`

```bash
sudo apt install git python3-usb
git clone https://github.com/Smeat/fusee-launcher
cd fusee-launcher
sed -i 's/tostring()/tobytes()/' fusee-launcher.py   # แก้ให้ใช้กับ Python รุ่นใหม่
```

### เตรียม microSD

ฟอร์แมตเป็น FAT32 (ข้อมูลเดิมหาย) แล้วคัดลอกทุกอย่างที่แตกจาก zip ของ Hekate ลงชั้นนอกสุด ใส่การ์ดกลับเข้า Switch

### ยิง

1. กด Power ค้าง 12 วินาทีให้ดับสนิท แล้วต่อ USB-C เข้าคอม
2. ถอด Joy-Con ขวา เสียบ jig ที่รางขวาให้สุด
3. กด **Vol+ ค้าง แล้วกด Power 1 ครั้ง** จอต้องดำ ถ้าขึ้นโลโก้ ให้เริ่มใหม่
4. ตรวจว่าคอมเห็นเครื่อง แล้วยิง

```bash
lsusb | grep 0955:7321
sudo python3 fusee-launcher.py --relocator intermezzo.bin ~/hekate.bin
```

จอ Switch ขึ้น Hekate แล้วถอด jig ได้ ถ้าขึ้น `Operation timed out` ต้องปิดเครื่องและเข้า RCM ใหม่ก่อนยิงซ้ำ

## 4. สำรองข้อมูลเดิมก่อนทำต่อ

> **อย่าข้ามขั้นนี้** เพราะขั้นถัดไปลบการ์ดทั้งใบ ไฟล์สำรองมีกุญแจประจำเครื่อง ห้ามแชร์หรือวางบนคลาวด์สาธารณะ ตอนทำจริง ตัวอ่านการ์ด USB อ่านข้อมูลเพี้ยนโดยไม่แจ้งเตือน จึงแนะนำให้คัดลอกผ่าน Hekate

1. ใน Hekate ไปที่ **Tools → Backup eMMC**
2. สำรองทั้ง **eMMC BOOT0 & BOOT1** และ **eMMC RAW GPP**
3. ไปที่ **Tools → USB Tools → SD Card** เพื่อให้คอมเห็นการ์ดผ่านสาย แล้วคัดลอกโฟลเดอร์ `backup` ลงคอม
4. เทียบ `sha256sum` ของต้นฉบับกับสำเนาทุกไฟล์ และเก็บอย่างน้อย 2 ที่

## 5. ลง Linux

โหลด **Kubuntu Noble 24.04** จาก `download.switchroot.org/ubuntu-noble/` เครื่องต้นแบบใช้รุ่น 5.1.2 ถ้าเว็บช้าให้ใช้ torrent

1. **Tools → Partition SD Card** แบ่งเป็น FAT32 และ Linux โดยเหลือ FAT32 อย่างน้อย 8 GB (เครื่องต้นแบบ FAT32 31 GB และ Linux 88 GB) **ขั้นนี้ลบการ์ดทั้งใบ**
2. เปิด **SD UMS** แล้วแตกไฟล์ .7z ลงชั้นนอกสุดของ FAT32 ห้ามสร้างโฟลเดอร์ครอบ
3. Eject การ์ดจากคอมให้เรียบร้อยก่อนถอดสาย
4. **Tools → Partition SD Card → Flash Linux**
5. **Nyx Options → Dump Joy-Con BT** โดยต่อ Joy-Con ทั้งสองข้าง และเคยจับคู่ในระบบเกมแล้ว
6. **More Configs → L4T Ubuntu Noble** แล้วตั้งชื่อผู้ใช้และรหัสผ่านตามจอ

## 6. ตั้งค่าให้พร้อมใช้

### Wi-Fi ที่ต่อเองตั้งแต่บูต

```bash
sudo nmcli --ask dev wifi connect "ชื่อ Wi-Fi"
```

ถ้าเราเตอร์ใช้ WPA2/WPA3 ผสมแล้วต่อไม่ได้ ให้เลือก WPA/WPA2 Personal ในตั้งค่า Wi-Fi

### อัปเดตระบบและภาษาไทย

```bash
sudo apt update && sudo apt dist-upgrade
sudo apt install fcitx5 fcitx5-libthai fcitx5-config-qt kde-config-fcitx5 \
  fonts-thai-tlwg fonts-noto-core language-pack-th
im-config -n fcitx5
```

รีบูต แล้วเพิ่ม **libthai** ใน Fcitx 5 Configuration สลับภาษาด้วย **Ctrl+Space**

### คีย์บอร์ดบลูทูธ

เปิดโหมดจับคู่ที่คีย์บอร์ด แล้วเพิ่มใน System Settings → Bluetooth ตั้งเป็น Trusted เพื่อให้ต่อเองหลังรีบูต

### Claude Code

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude
```

เครื่องมี RAM 4 GB งานหนักควรสั่งไปทำบนคอมเครื่องอื่นผ่าน SSH

### เข้าถึงจากนอกบ้าน (ไม่บังคับ)

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

การ์ดของเครื่องต้นแบบไม่ได้เข้ารหัส ผู้ที่ถอดการ์ดไปอ่านข้อมูลได้ ถ้าเครื่องหายให้ลบเครื่องออกจาก Tailscale และลบกุญแจ SSH ของเครื่องทันที

## 7. พิมพ์เคสและประกอบ

![ภาพจำลอง: ตอนปิด 222 × 117.5 × 29.4 มม.](docs/images/closed.png)

*ภาพจำลอง: ตอนปิด 222 × 117.5 × 29.4 มม.*

![ภาพจำลอง: ตอนตั้งโต๊ะ สาย USB-C ออกด้านบน](docs/images/desk.png)

*ภาพจำลอง: ตอนตั้งโต๊ะ สาย USB-C ออกด้านบน*

| ชิ้น | เวลา | ASA |
|---|---|---|
| ตัวยึด Switch พร้อมขาพับในตัว | 2 ชม. 7 นาที | 68 กรัม |
| ถาดคีย์บอร์ด | 1 ชม. 13 นาที | 44 กรัม |

- พิมพ์ชั้น 0.20 มม. ไม่ใช้ซัพพอร์ต ฐานพิมพ์ 90°C
- วัดคีย์บอร์ดและ Switch จริงก่อน แล้วพิมพ์ชิ้นทดสอบรางเพื่อเลือกระยะเผื่อ 0.2 / 0.3 / 0.4 มม.
- ใส่ Switch กลับหัว 180° ให้ USB-C อยู่ด้านบน แล้วหมุนภาพกับทัชใน Linux

```bash
kscreen-doctor output.DSI-0.rotation.inverted
xinput set-prop touchscreen "Coordinate Transformation Matrix" -1 0 1 0 -1 1 0 0 1
```

ใส่สองบรรทัดนี้ในสคริปต์ แล้วเพิ่มใน System Settings → Autostart

> **เคสรุ่นนี้ยังไม่สมบูรณ์** ตัวยึดพอดีกับ Switch แต่ถาดบิดเล็กน้อย เมื่อใส่คีย์บอร์ดแล้วเลื่อนปิดไม่ได้เพราะปุ่มชน และไม่มีช่องกดสวิตช์คีย์บอร์ด แบบใหม่เป็นฝาพับพร้อมโครงตัว U ออกแบบแล้วแต่ยังไม่รวมในชุดนี้

## 8. เปิดเครื่องในชีวิตประจำวัน

| ต้องการ | ทำอย่างไร | jig |
|---|---|---|
| พักเครื่อง | ปล่อยให้จอดับ เสียบชาร์จถ้าวางไว้นาน | ไม่ใช้ |
| รีบูตกลับเข้า Linux | สั่ง Restart ตามปกติ | ไม่ใช้ |
| รีบูตเข้าเมนู Hekate | ใช้คำสั่งด้านล่าง หรือติดตั้งคำสั่ง `hekate` จาก `scripts/switch` | ไม่ใช้ |
| ดับสนิทหรือแบตหมด | เข้า RCM และยิง Hekate ตามข้อ 3 แล้วเลือก More Configs หรือใช้ `scripts/pc/switch-rcm.sh` | **ใช้** |

```bash
echo bootloader > /sys/devices/r2p/action && systemctl reboot
```

ถ้าเปิดแล้วเข้าจอสวิตช์ แปลว่าเครื่องเคยดับสนิท ไม่ได้แปลว่า Linux หาย เวลาออกนอกสถานที่ให้พก jig สาย และอุปกรณ์สำหรับยิงไปด้วย

## 9. ปัญหาที่พบบ่อย

| อาการ | วิธีแก้ |
|---|---|
| ขึ้นโลโก้แทนจอดำ | jig ไม่แตะขา เสียบให้สุดแล้วเริ่มใหม่ |
| จอดำแต่คอมไม่เห็นเครื่อง | เปลี่ยนสายหรือช่อง USB ถ้ายังไม่เจอให้ชาร์จแบต เครื่องอาจแค่ปิดอยู่ |
| Linux เหมือนดับเอง | อาจแค่จอดับประหยัดไฟ แตะจอหรือกด Power สั้น ๆ อย่ากดค้าง |
| ภาษาไทยหายหลังรีบูต | Fcitx อาจเขียนทับค่า ปิด Fcitx ก่อนแก้ไฟล์ profile แล้วเปิดใหม่ |
| พิมพ์ jig เองแล้วใส่ลวดไม่ได้ | รู 0.7 มม. ของแบบเดิมเล็กเกินไป เราขยายแบบเป็น 1.2 มม. แต่สุดท้ายใช้ jig ที่ซื้อ |

**ยังไม่ได้ทดสอบ:** การรีบูตจริงทั้งสองแบบในข้อ 8 ตรวจแล้วเพียงว่าเครื่องรับค่าได้ ครั้งแรกให้ลองตอนมี jig และคอมอยู่ใกล้ตัว  
**อ้างอิง:** บันทึกการทำจริงของ MakerHub · wiki.switchroot.org/wiki/linux/l4t-ubuntu-noble-installation-guide · README ของ Switchroot 5.1.2

## ไฟล์ในรีโปนี้

| ที่อยู่ | ใช้ทำอะไร |
|---|---|
| [docs/switch-cyberdeck-guide-th.pdf](docs/switch-cyberdeck-guide-th.pdf) | คู่มือฉบับพิมพ์ 5 หน้า |
| [scripts/pc/switch-rcm.sh](scripts/pc/switch-rcm.sh) | รันบนคอม: รอ RCM แล้วยิง Hekate |
| [scripts/switch/setup-thai.sh](scripts/switch/setup-thai.sh) | รันบน Switch: ติดตั้งคีย์บอร์ดและฟอนต์ไทย |
| [scripts/switch/deck-rotate](scripts/switch/deck-rotate) | หมุนจอและทัช 180° สำหรับเคส |
| [scripts/switch/hekate](scripts/switch/hekate) | รีบูตเข้าเมนู Hekate (`hekate --check` ตรวจโดยไม่รีบูต) |
| [case/slide-simple/stl](case/slide-simple/stl) | ไฟล์พิมพ์: `test_rail` (พิมพ์ก่อน), `holder`, `tray` |
| [case/slide-simple/step](case/slide-simple/step) | ไฟล์แก้แบบใน CAD |
| [case/slide-simple/ss.py](case/slide-simple/ss.py) | ซอร์สเคส (Python + build123d) ใช้ขนาดจาก [case/params.json](case/params.json) |

ติดตั้งสคริปต์บน Switch:

```bash
mkdir -p ~/.local/bin ~/.local/share/applications
cp scripts/switch/hekate scripts/switch/deck-rotate ~/.local/bin/
cp scripts/switch/reboot-hekate.desktop ~/.local/share/applications/
```

สร้างไฟล์เคสใหม่หลังแก้ขนาด:

```bash
pip install build123d trimesh numpy scipy networkx
cd case/slide-simple && python ss.py && python print_parts.py
```

## ของที่ต้องโหลดจากเจ้าของผลงานเอง

รีโปนี้ไม่ได้แจกไฟล์เหล่านี้ซ้ำ

- [Hekate](https://github.com/CTCaer/hekate/releases)
- [fusee-launcher](https://github.com/Smeat/fusee-launcher) (`switch-rcm.sh` โหลดให้เอง)
- [Kubuntu Noble สำหรับ Switch](https://download.switchroot.org/ubuntu-noble/)
- [แบบ RCM jig](https://www.printables.com/model/18688) ถ้าต้องการพิมพ์เอง

ห้ามอัปโหลดไฟล์สำรอง NAND หรือกุญแจของเครื่องขึ้นรีโป

## สัญญาอนุญาต

สคริปต์ แบบเคส และคู่มือใช้ [Apache-2.0](LICENSE) โครงการนี้ไม่เกี่ยวข้องกับ Nintendo การดัดแปลงอาจทำให้หมดประกันหรือเครื่องเสียหาย โปรดรับความเสี่ยงเอง
