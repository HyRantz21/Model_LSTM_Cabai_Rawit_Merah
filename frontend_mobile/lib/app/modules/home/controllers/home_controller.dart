import 'dart:async'; // Tambahkan ini untuk fitur Timeout
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:http/http.dart' as http;
import 'package:intl/intl.dart';

class HomeController extends GetxController {
  final currentIndex = 0.obs;

  final isLoading = true.obs;
  final predictedPrice = Rxn<double>();
  final historiHarga = <double>[].obs;
  final errorMessage = ''.obs;

  final hargaControllers = List.generate(7, (index) => TextEditingController());

  @override
  void onInit() {
    super.onInit();
    fetchHistory();
  }

  @override
  void onClose() {
    for (var controller in hargaControllers) {
      controller.dispose();
    }
    super.onClose();
  }

  void changeTab(int index) {
    currentIndex.value = index;
  }

  // ===============================================
  // 1. MENGAMBIL DATA HISTORIS DENGAN ERROR HANDLING
  // ===============================================
  Future<void> fetchHistory() async {
    isLoading.value = true;
    errorMessage.value = '';

    try {
      final url = Uri.parse('http://10.0.2.2:8000/api/history');

      // Tambahkan Timeout 10 detik agar tidak loading selamanya jika server mati
      final response = await http
          .get(url, headers: {'Content-Type': 'application/json'})
          .timeout(const Duration(seconds: 7));

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['status'] == 'success') {
          List<dynamic> historyRaw = data['data']['histori_harga'];
          historiHarga.value = historyRaw
              .map((e) => (e as num).toDouble())
              .toList();

          if (historiHarga.length == 7) {
            for (int i = 0; i < 7; i++) {
              hargaControllers[i].text = historiHarga[i].toInt().toString();
            }
          }
        } else {
          _showErrorFallback("Format detail respons server tidak dikenali.");
        }
      } else {
        _showErrorFallback(
          "Gagal menghubungi server. Status code: ${response.statusCode}",
        );
      }
    } on TimeoutException {
      _showErrorFallback(
        "Koneksi ke server memakan waktu terlalu lama (Timeout). Pastikan server Python Anda menyala.",
      );
    } catch (e) {
      _showErrorFallback(
        "Terjadi masalah jaringan atau server terputus.\n\nPastikan koneksi internet aktif.",
      );
    } finally {
      isLoading.value = false;
    }
  }

  // Fungsi pembantu untuk menampilkan Error saat Fetch History
  void _showErrorFallback(String message) {
    if (historiHarga.isEmpty) {
      // Jika layar kosong, tampilkan pesan error besar di tengah layar
      errorMessage.value = message;
    } else {
      // Jika layar sudah ada grafiknya (misal gagal saat Refresh/Swipe down)
      Get.snackbar(
        'Koneksi Terputus',
        message,
        backgroundColor: Colors.red[800],
        colorText: Colors.white,
        snackPosition: SnackPosition.BOTTOM,
        margin: const EdgeInsets.all(16),
        icon: const Icon(Icons.wifi_off, color: Colors.white),
      );
    }
  }

  // ===============================================
  // 2. MELAKUKAN PREDIKSI DENGAN ERROR HANDLING
  // ===============================================
  Future<void> fetchInteractivePrediction() async {
    List<int> enteredValues = [];

    // Validasi Form Input (SPESIFIK)
    for (int i = 0; i < hargaControllers.length; i++) {
      String rawText = hargaControllers[i].text.trim();
      String labelHari = i == 6 ? "Hari Ini (H-0)" : "H-${6 - i}";

      // Skenario 1: Input Kosong (Sesuai TC-07)
      if (rawText.isEmpty) {
        _showFormValidationError(
          'Masukkan harga hari ini',
          'Kolom $labelHari tidak boleh kosong.',
        );
        return;
      }

      // Skenario 2: Input Mengandung Huruf/Karakter Lain (Sesuai TC-04)
      int? val = int.tryParse(rawText);
      if (val == null) {
        _showFormValidationError(
          'Format harga tidak valid',
          'Kolom $labelHari harus berupa angka.',
        );
        return;
      }

      // Skenario 3: Input Nilai Negatif (Sesuai TC-05)
      if (val < 0) {
        _showFormValidationError(
          'Harga tidak boleh negatif',
          'Kolom $labelHari tidak boleh bernilai minus.',
        );
        return;
      }

      enteredValues.add(val);
    }

    isLoading.value = true;
    int hargaHariIni = enteredValues.last;

    try {
      final url = Uri.parse('http://10.0.2.2:8000/api/predict/interactive');

      // Tambahkan Timeout 15 detik untuk antisipasi pemrosesan model LSTM yang berat
      final response = await http
          .post(
            url,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({"harga_hari_ini": hargaHariIni}),
          )
          .timeout(const Duration(seconds: 15));

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['status'] == 'success') {
          predictedPrice.value = data['data']['prediksi_besok'];

          List<dynamic> historyRaw = data['data']['histori_harga'];
          historiHarga.value = historyRaw
              .map((e) => (e as num).toDouble())
              .toList();

          final formatter = NumberFormat.currency(
            locale: 'id_ID',
            symbol: 'Rp ',
            decimalDigits: 0,
          );
          final hasil = formatter.format(predictedPrice.value);

          // Tampilkan Notifikasi Sukses
          Get.snackbar(
            'Sukses',
            'Prediksi AI Berhasil: $hasil',
            backgroundColor: Colors.green[700],
            colorText: Colors.white,
            icon: const Icon(Icons.check_circle, color: Colors.white),
          );

          // Tampilkan Bottom Sheet
          _showResultBottomSheet(hasil);
        }
      } else {
        // Jika Server menolak (misal error 500)
        String msg = "Terjadi kesalahan internal pada server.";
        try {
          final errData = jsonDecode(response.body);
          msg = errData['detail'] ?? msg;
        } catch (_) {}
        _showPredictionError(msg);
      }
    } on TimeoutException {
      _showPredictionError(
        "Server terlalu sibuk atau mati. Permintaan dibatalkan (Timeout).",
      );
    } catch (e) {
      _showPredictionError(
        "Gagal terhubung ke server. Periksa koneksi internet Anda.",
      );
    } finally {
      isLoading.value = false;
    }
  }

  // Fungsi pembantu untuk memunculkan pesan validasi form yang spesifik
  void _showFormValidationError(String title, String message) {
    Get.snackbar(
      title, // Menjadi Header Snackbar (Contoh: "Format harga tidak valid")
      message, // Menjadi Sub-teks (Contoh: "Kolom H-0 harus berupa angka.")
      backgroundColor: Colors.red[600],
      colorText: Colors.white,
      snackPosition: SnackPosition.TOP,
      duration: const Duration(seconds: 3),
      margin: const EdgeInsets.all(16),
      icon: const Icon(Icons.warning_amber_rounded, color: Colors.white),
    );
  }

  // Fungsi pembantu untuk memunculkan peringatan (Snackbar) jika prediksi gagal
  void _showPredictionError(String message) {
    Get.snackbar(
      'Gagal Melakukan Prediksi',
      message,
      backgroundColor: Colors.red[800],
      colorText: Colors.white,
      snackPosition: SnackPosition.TOP,
      duration: const Duration(seconds: 4),
      margin: const EdgeInsets.all(16),
      icon: const Icon(Icons.error_outline, color: Colors.white),
    );
  }

  // Fungsi pembantu untuk merapikan kode Bottom Sheet
  void _showResultBottomSheet(String hasil) {
    Get.bottomSheet(
      Container(
        padding: const EdgeInsets.all(24),
        decoration: const BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.only(
            topLeft: Radius.circular(24),
            topRight: Radius.circular(24),
          ),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 48,
              height: 6,
              decoration: BoxDecoration(
                color: Colors.grey[300],
                borderRadius: BorderRadius.circular(10),
              ),
            ),
            const SizedBox(height: 24),
            const Icon(Icons.auto_graph, color: Colors.red, size: 56),
            const SizedBox(height: 16),
            const Text(
              'Prediksi Harga Besok',
              style: TextStyle(
                fontSize: 16,
                color: Colors.black54,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              hasil,
              style: const TextStyle(
                fontSize: 38,
                fontWeight: FontWeight.w900,
                color: Colors.black87,
                letterSpacing: -1,
              ),
            ),
            const SizedBox(height: 32),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () {
                  Get.back();
                  changeTab(0);
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.red[600],
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                child: const Text(
                  'Lihat Titik Grafik',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
      isScrollControlled: true,
    );
  }
}
