import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:http/http.dart' as http;

class HomeController extends GetxController {
  final isLoading = true.obs;
  final predictedPrice = Rxn<double>();
  final historiHarga = <double>[].obs;
  final errorMessage = ''.obs;

  final hargaController = TextEditingController();

  @override
  void onInit() {
    super.onInit();
    // Fetch initial history to populate text field and chart
    fetchHistory();
  }

  @override
  void onClose() {
    hargaController.dispose();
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

          if (historiHarga.isNotEmpty) {
            hargaController.text = historiHarga.last.toInt().toString();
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
    String rawText = hargaController.text.trim();

    if (rawText.isEmpty) {
      Get.snackbar(
        'Error',
        'masukan harga hari ini',
        backgroundColor: Colors.red,
        colorText: Colors.white,
      );
      return;
    }

    int? hargaHariIni = int.tryParse(rawText);

    if (hargaHariIni == null) {
      Get.snackbar(
        'Error',
        'Format harga tidak valid',
        backgroundColor: Colors.red,
        colorText: Colors.white,
      );
      return;
    }

    if (hargaHariIni < 0) {
      Get.snackbar(
        'Error',
        'Harga tidak boleh negatif',
        backgroundColor: Colors.red,
        colorText: Colors.white,
      );
      return;
    }

    isLoading.value = true;
    errorMessage.value = '';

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
