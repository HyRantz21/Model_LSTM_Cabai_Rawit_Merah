import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:http/http.dart' as http;
import 'package:intl/intl.dart';

class HomeController extends GetxController {
  final isLoading = true.obs;
  final predictedPrice = Rxn<double>();
  final historiHarga = <double>[].obs;
  final errorMessage = ''.obs;

  final hargaControllers = List.generate(7, (index) => TextEditingController());

  @override
  void onInit() {
    super.onInit();
    // Fetch initial history to populate text field and chart
    fetchHistory();
  }

  @override
  void onClose() {
    for (var controller in hargaControllers) {
      controller.dispose();
    }
    super.onClose();
  }

  Future<void> fetchHistory() async {
    isLoading.value = true;
    errorMessage.value = '';

    try {
      final url = Uri.parse('http://10.0.2.2:8000/api/history');
      final response = await http.get(
        url,
        headers: {'Content-Type': 'application/json'},
      );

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
          errorMessage.value = "Format detail respons server tidak dikenali.";
        }
      } else {
        errorMessage.value =
            "Gagal menghubungi server. Status code: ${response.statusCode}";
      }
    } catch (e) {
      errorMessage.value =
          "Terjadi masalah jaringan atau server terputus.\n\nDetail Error:\n$e";
    } finally {
      isLoading.value = false;
    }
  }

  Future<void> fetchInteractivePrediction() async {
    List<int> enteredValues = [];

    for (var controller in hargaControllers) {
      String rawText = controller.text.trim();

      if (rawText.isEmpty) {
        Get.snackbar(
          'Error',
          'masukan harga hari ini',
          backgroundColor: Colors.red,
          colorText: Colors.white,
        );
        return;
      }

      int? val = int.tryParse(rawText);

      if (val == null) {
        Get.snackbar(
          'Error',
          'Format harga tidak valid',
          backgroundColor: Colors.red,
          colorText: Colors.white,
        );
        return;
      }

      if (val < 0) {
        Get.snackbar(
          'Error',
          'Harga tidak boleh negatif',
          backgroundColor: Colors.red,
          colorText: Colors.white,
        );
        return;
      }
      enteredValues.add(val);
    }

    isLoading.value = true;
    errorMessage.value = '';

    // Karena backend masih menggunakan sliding window 6 data + 1 input,
    // kita asumsikan yang dikirim ke API hanya harga_hari_ini (index 6 / last).
    int hargaHariIni = enteredValues.last;

    try {
      // 1. HTTP POST Request sesuai Endpoint interaktif
      final url = Uri.parse('http://10.0.2.2:8000/api/predict/interactive');

      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({"harga_hari_ini": hargaHariIni}),
      );

      // 2. Response Handling
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['status'] == 'success') {
          predictedPrice.value = data['data']['prediksi_besok'];

          // Konversi histori harga dari JSON
          List<dynamic> historyRaw = data['data']['histori_harga'];
          historiHarga.value = historyRaw
              .map((e) => (e as num).toDouble())
              .toList();
              
          // Menampilkan Notifikasi & BottomSheet
          final formatter = NumberFormat.currency(locale: 'id_ID', symbol: 'Rp ', decimalDigits: 0);
          final hasil = formatter.format(predictedPrice.value);

          Get.snackbar(
            'Sukses',
            'Prediksi Berhasil: $hasil',
            backgroundColor: Colors.green[600],
            colorText: Colors.white,
            snackPosition: SnackPosition.TOP,
          );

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
                  const Icon(Icons.show_chart, color: Colors.red, size: 56),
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
                      onPressed: () => Get.back(),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.red[600],
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                        elevation: 0,
                      ),
                      child: const Text(
                        'Kembali ke Dashboard',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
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

        } else {
          errorMessage.value = "Format detail respons server tidak dikenali.";
        }
      } else {
        try {
          final errData = jsonDecode(response.body);
          errorMessage.value =
              errData['detail'] ?? "Status code error: ${response.statusCode}";
        } catch (_) {
          errorMessage.value =
              "Gagal menghubungi server. Status code: ${response.statusCode}";
        }
      }
    } catch (e) {
      errorMessage.value =
          "Terjadi masalah jaringan atau server terputus.\n\nDetail Error:\n$e";
    } finally {
      isLoading.value = false;
    }
  }
}
