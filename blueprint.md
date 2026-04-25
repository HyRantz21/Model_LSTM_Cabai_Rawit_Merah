"Saya ingin melakukan Refactoring (Clean Code) sekaligus meningkatkan UX hasil prediksi agar pengguna tidak perlu scroll ke atas.

Tugas 1: Refactoring Widgets

Buat folder widgets di dalam direktori home.

Pecah home_view.dart menjadi file terpisah: prediction_card.dart, simulation_form.dart (termasuk ExpansionTile), history_chart.dart, dan history_list.dart.

Pastikan home_view.dart hanya bertugas menyusun widget-widget tersebut.

Tugas 2: Implementasi Floating Result (UX Improvement)

Di HomeController, pada fungsi fetchInteractivePrediction(), setelah data berhasil diterima dari API:

Munculkan Get.snackbar di bagian atas layar dengan pesan: 'Prediksi Berhasil: Rp ${hasil}'.

OPSIONAL: Selain snackbar, tampilkan juga Get.bottomSheet yang elegan berisi kartu hasil prediksi sehingga pengguna langsung bisa melihat angka besarnya tanpa scroll ke atas.

Pastikan pesan error (seperti input negatif atau kosong) tetap muncul menggunakan snackbar berwarna merah sesuai aturan pengujian kita.

Tugas 3: Perbaikan Pesan Error (TC-07)

Ubah pesan error saat input kosong menjadi: 'masukan harga hari ini' agar persis sesuai dengan rencana pengujian fungsional.

Silakan kerjakan pemisahan file dan pembaruan logika ini sekarang."