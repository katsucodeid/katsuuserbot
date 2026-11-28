# KatsuCoinID — Integrasi Katsu Userbot

KatsuCoinID (KCI) pada tahap ini adalah **kredit internal ekosistem bot**, disimpan di MongoDB milik instalasi Katsu Userbot. Saldo ini bukan token blockchain, bukan rekening uang elektronik, tidak dapat ditarik menjadi rupiah, dan tidak memiliki harga pasar yang dapat dijamin. Harga acuan Rp100/KCI hanya dipakai untuk menyetarakan biaya paket pada tahap internal.

## Perintah pengguna

| Perintah | Fungsi |
|---|---|
| `/kci` | Membuat wallet saat pertama digunakan dan melihat saldo |
| `/dailykci` | Klaim reward harian 2 KCI, sekali per tanggal WIB |
| `/tf <user_id> <jumlah>` | Transfer KCI ke Telegram numeric user ID |
| `/kcitx` | Melihat 10 transaksi terbaru |
| `/buykci premium [bulan]` | Membeli Premium dengan KCI |
| `/buykci ultra [bulan]` | Membeli Ultra Premium dengan KCI |
| `/upgradekci [bulan]` | Upgrade Premium ke Ultra Premium dengan KCI |

Semua perintah ekonomi dibatasi ke chat pribadi bot utama.

## Perintah Owner/Developer

| Perintah | Fungsi |
|---|---|
| `/kciaward <user_id> <jumlah> [alasan]` | Memberikan reward KCI dan mencatat penerbitannya |

Owner yang tercantum dalam konfigurasi owner dinamis dan Developer yang ID-nya tercantum di variabel `DEVS` memiliki saldo tak terbatas. Saldo tak terbatas adalah hak akses (tidak disimpan sebagai angka besar), sehingga tidak perlu dicetak sebagai jumlah wallet tetap. Transfer dari akun istimewa ke pengguna biasa dicatat sebagai penerbitan/transfer istimewa.

## Reward

- Bonus wallet baru: 5 KCI sekali saat pengguna pertama kali menjalankan `/kci`.
- Reward harian: 2 KCI sekali per hari kalender Asia/Jakarta melalui `/dailykci`.
- Referral: 10 KCI untuk pemilik link ketika pengguna baru pertama kali memulai bot melalui deep link referral; satu user hanya bisa dirujuk sekali dan self-referral ditolak.
- Owner/Developer tidak memerlukan klaim reward karena saldo mereka unlimited.
- Reward admin dapat diberikan melalui `/kciaward` dan wajib menyertakan alasan jika ingin jejak audit yang jelas.

## Biaya paket

Nilai internal dihitung dari harga acuan Rp100/KCI dan harga paket yang saat ini digunakan modul pembayaran:

| Paket | Biaya |
|---|---:|
| Premium | 100 KCI per bulan |
| Ultra Premium | 250 KCI per bulan |
| Upgrade Premium ke Ultra | 50 KCI per bulan |

Durasi pembelian dibatasi 1–12 bulan mengikuti batas paket bot saat ini. Pembelian menambah masa aktif dari tanggal kedaluwarsa yang masih berlaku, jika ada.

## Transfer dan notifikasi

Format wajib: `/tf 123456789 50`.

- Pengirim dan penerima harus menggunakan Telegram numeric user ID.
- Bot mencoba mengirim notifikasi pribadi ke penerima setelah transfer tercatat.
- Telegram tidak mengizinkan bot memulai percakapan pribadi dengan pengguna yang belum pernah menekan `/start`; dalam kondisi itu transfer tetap tercatat dan pengirim diberi tahu bahwa notifikasi tidak terkirim.
- Transfer dibatasi ke chat pribadi untuk mengurangi risiko salah kirim.
- Pengelola disarankan menjalankan satu instance bot utama. Lock proses mencegah dua perintah ekonomi lokal saling menimpa; untuk deployment multi-instance, pindahkan operasi transfer ke transaksi MongoDB multi-document (replica set/Atlas) sebelum mengaktifkannya.

## Penyimpanan

Koleksi MongoDB:
- `katsucoin_wallets`: saldo wallet dan profil ringan.
- `katsucoin_transactions`: ledger transaksi.
- `katsucoin_daily_claims`: klaim harian dengan ID unik per pengguna/tanggal.

Saldo finite disimpan sebagai integer KCI. Owner/Developer dikenali melalui `is_owner(user_id)` dan daftar `DEVS` dari konfigurasi. Modul dimuat otomatis karena loader mengimpor semua file Python langsung di `PyroUbot/modules/`.

## Integrasi website dan blockchain

Saldo bot pada implementasi ini berada di database MongoDB Katsu Userbot. Saldo tersebut **belum otomatis tersinkron dengan dashboard KatsuCoinID di Katsuweb**, Supabase, atau blockchain. Sinkronisasi lintas platform harus dibuat sebagai API terautentikasi dengan ledger bersama dan idempotency key; jangan menyalin saldo melalui endpoint publik atau mempercayai angka dari frontend.

Sebelum perdagangan, penarikan rupiah, atau peluncuran token blockchain, lakukan kajian kepatuhan dan gunakan infrastruktur yang sesuai peraturan. Jangan mengiklankan saldo internal ini sebagai aset yang dapat dicairkan atau menjanjikan keuntungan.


## Referral dan antarmuka bot

- Pesan `/start` menampilkan nilai acuan KCI, harga paket, bonus awal, daily reward, dan referral.
- Tombol KatsuCoinID pada menu `/start` membuka panel saldo, daily reward, referral, dan riwayat.
- Link referral menggunakan Telegram deep-link `?start=ref_<user_id>`. Bonus referral 10 KCI hanya diberikan ketika wallet pengguna baru pertama kali dibuat lewat `/start`; setiap pengguna hanya dapat dihitung satu kali dan referral diri sendiri ditolak.
- Setelah konfirmasi durasi pembelian, pengguna dapat memilih pembayaran KCI atau pembayaran biasa. Harga Userbot/Premium tunai ditetapkan Rp15.000 per bulan, setara 150 KCI.
