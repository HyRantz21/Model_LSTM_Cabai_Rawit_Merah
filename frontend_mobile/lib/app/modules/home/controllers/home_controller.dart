import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:http/http.dart' as http;

class HomeController extends GetxController {
  // Controller form untuk 7 hari terakhir
  final List<TextEditingController> controllers = List.generate(
    7, (_) => TextEditingController()
  );

  final isLoading = false.obs;
  final predictedPrice = Rxn<double>();
  final errorMessage = ''.obs;

  @override
  void onClose() {
    // Bersihkan resource saat controller dihancurkan
    for (var c in controllers) {
      c.dispose();
    }
    super.onClose();
  }

  Future<void> submitPrediction() async {
    // 1. Validasi Input
    List<double> prices = [];
    for (int i = 0; i < controllers.length; i++) {
        String input = controllers[i].text.trim();
        if (input.isEmpty) {
           errorMessage.value = "Data harga hari ke-${i+1} tidak boleh kosong.";
           Get.snackbar(
             "Input Tidak Valid", 
             errorMessage.value, 
             snackPosition: SnackPosition.BOTTOM,
             backgroundColor: Colors.red[100],
             colorText: Colors.red[900],
             margin: const EdgeInsets.all(16)
           );
           return;
        }
        
        double? val = double.tryParse(input);
        if (val == null) {
           errorMessage.value = "Data harga hari ke-${i+1} harus berupa angka (contoh: 45000).";
           Get.snackbar(
             "Input Tidak Valid", 
             errorMessage.value, 
             snackPosition: SnackPosition.BOTTOM,
             backgroundColor: Colors.red[100],
             colorText: Colors.red[900],
             margin: const EdgeInsets.all(16)
           );
           return;
        }
        prices.add(val);
    }

    // 2. Persiapan Request
    errorMessage.value = '';
    isLoading.value = true;
    predictedPrice.value = null;

    try {
      // POST ke Backend API (akses localhost Host menggunakan 10.0.2.2 dari Emulator per permintaan user)
      final url = Uri.parse('http://10.0.2.2:8000/api/predict');
      
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        // JSON format sesuai permintaan: {"prices": [1,2,3,4,5,6,7]}
        body: jsonEncode({"prices": prices}),
      );

      // 3. Penanganan Respons
      if (response.statusCode == 200) {
         final data = jsonDecode(response.body);
         if (data['status'] == 'success') {
            predictedPrice.value = data['data']['predicted_price'];
         } else {
            errorMessage.value = "Format detail respons server tidak dikenali.";
         }
      } else {
         try {
           final errData = jsonDecode(response.body);
           errorMessage.value = errData['detail'] ?? "Status code error: ${response.statusCode}";
         } catch (_) {
           errorMessage.value = "Gagal menghubungi server. Status code: ${response.statusCode}";
         }
      }
    } catch (e) {
      errorMessage.value = "Terjadi masalah jaringan atau server terputus.\n\nDetail Error:\n$e";
    } finally {
      isLoading.value = false;
    }
  }
}
