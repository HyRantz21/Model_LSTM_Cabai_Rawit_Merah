"File home_view.dart saat ini terlalu panjang (monolithic). Saya ingin melakukan refactoring agar kode ini menganut prinsip Clean Code dengan memisahkan UI menjadi komponen-komponen kecil (Reusable Widgets).

Tugas 1: Buat Folder Widgets
Buat folder widgets di dalam direktori home (sejajar dengan views, controllers, bindings).

Tugas 2: Ekstrak Komponen menjadi File Terpisah
Buat 4 file widget baru di dalam folder widgets tersebut. Tiap widget harus menerima HomeController (via GetView atau parameter) dan currencyFormatter jika diperlukan:

prediction_card.dart: Berisi UI Card "Prediksi Harga Besok" beserta angka besarnya.

simulation_form.dart: Berisi UI Card "Simulasi Prediksi" (termasuk TextField Hari Ini, ExpansionTile untuk H-6 s/d H-1, dan tombol Hitung Prediksi).

history_chart.dart: Berisi UI Card untuk LineChart dari package fl_chart.

history_list.dart: Berisi ListView.builder yang menampilkan histori 7 hari.

Tugas 3: Bersihkan home_view.dart
Setelah keempat widget di atas dibuat, rombak isi home_view.dart. File ini sekarang HANYA bertugas memanggil widget-widget tersebut secara berurutan. Contoh kerangka barunya di dalam SingleChildScrollView:

Dart
PredictionCard(),
const SizedBox(height: 16),
SimulationForm(),
const SizedBox(height: 40),
HistoryChart(),
const SizedBox(height: 16),
HistoryList(),

Pastikan semua import sudah benar dan aplikasi tetap berjalan normal tanpa mengubah logic atau state management sama sekali. Silakan kerjakan."