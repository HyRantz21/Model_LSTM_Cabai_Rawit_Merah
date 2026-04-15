import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../controllers/home_controller.dart';
import 'package:intl/intl.dart';

class HomeView extends GetView<HomeController> {
  const HomeView({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    // Pemformat nilai Rupiah yang elegan
    final currencyFormat = NumberFormat.currency(locale: 'id_ID', symbol: 'Rp ', decimalDigits: 0);

    return Scaffold(
      backgroundColor: Colors.grey[50], // Background terang dan bersih
      appBar: AppBar(
        title: const Text('Prediksi Harga Cabai', style: TextStyle(fontWeight: FontWeight.bold)),
        centerTitle: true,
        elevation: 0,
        backgroundColor: Colors.red, // Aksen Cabai
        foregroundColor: Colors.white,
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 32.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text(
                'Masukkan Histori Harga',
                style: TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.bold,
                  color: Colors.black87,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Harap masukkan 7 data harga harian secara berurutan, mulai dari tujuh hari yang lalu berturut-turut hingga hari ini.',
                style: TextStyle(fontSize: 14, color: Colors.black54, height: 1.4),
              ),
              const SizedBox(height: 32),
              
              // Form Generatif 1 - 7
              ...List.generate(7, (index) {
                return Padding(
                  padding: const EdgeInsets.only(bottom: 16.0),
                  child: TextField(
                    controller: controller.controllers[index],
                    keyboardType: const TextInputType.numberWithOptions(decimal: true),
                    decoration: InputDecoration(
                        labelText: 'Harga Hari ke-${index + 1}',
                        hintText: 'Contoh: 45000',
                        prefixIcon: const Icon(Icons.monetization_on_outlined, color: Colors.black45),
                        filled: true,
                        fillColor: Colors.white,
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: BorderSide(color: Colors.grey[300]!),
                        ),
                        enabledBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: BorderSide(color: Colors.grey[300]!),
                        ),
                        focusedBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: const BorderSide(color: Colors.red, width: 2),
                        ),
                        contentPadding: const EdgeInsets.symmetric(vertical: 16)
                    ),
                  ),
                );
              }),
              
              const SizedBox(height: 24),
              
              // Submit button
              Obx(() => SizedBox(
                height: 56,
                child: ElevatedButton(
                    onPressed: controller.isLoading.value ? null : () => controller.submitPrediction(),
                    style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.red,
                        foregroundColor: Colors.white,
                        shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12)
                        ),
                        elevation: controller.isLoading.value ? 0 : 4,
                    ),
                    child: controller.isLoading.value 
                        ? const SizedBox(
                          width: 24, height: 24,
                          child: CircularProgressIndicator(color: Colors.white, strokeWidth: 3)
                        )
                        : const Text(
                          'PREDIKSI SEKARANG',
                          style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, letterSpacing: 1.2)
                        )
                ),
              )),
              
              const SizedBox(height: 48),
              
              // Result Card
              Obx(() {
                 if (controller.predictedPrice.value != null) {
                    return Container(
                      decoration: BoxDecoration(
                        boxShadow: [
                          BoxShadow(
                            color: Colors.red.withOpacity(0.15),
                            blurRadius: 20,
                            spreadRadius: -5,
                            offset: const Offset(0, 10),
                          )
                        ]
                      ),
                      child: Card(
                        elevation: 0,
                        shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(20),
                            side: BorderSide(color: Colors.red[100]!, width: 2)
                        ),
                        color: Colors.white,
                        child: Padding(
                          padding: const EdgeInsets.all(32.0),
                          child: Column(
                            children: [
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                                decoration: BoxDecoration(
                                  color: Colors.red[50],
                                  borderRadius: BorderRadius.circular(20)
                                ),
                                child: const Text(
                                   'Estimasi Harga Cabai Besok',
                                   style: TextStyle(fontSize: 14, color: Colors.red, fontWeight: FontWeight.bold),
                                ),
                              ),
                              const SizedBox(height: 24),
                              Text(
                                 currencyFormat.format(controller.predictedPrice.value),
                                 style: const TextStyle(
                                    fontSize: 36, 
                                    fontWeight: FontWeight.w900, 
                                    color: Colors.black87,
                                    letterSpacing: -1
                                 ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                 } else if (controller.errorMessage.value.isNotEmpty) {
                    return Container(
                       padding: const EdgeInsets.all(20),
                       decoration: BoxDecoration(
                          color: Colors.red[50],
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: Colors.red[100]!)
                       ),
                       child: Column(
                         children: [
                           const Icon(Icons.error_outline, color: Colors.red, size: 36),
                           const SizedBox(height: 12),
                           Text(
                              controller.errorMessage.value,
                              textAlign: TextAlign.center,
                              style: TextStyle(color: Colors.red[800], height: 1.5),
                           ),
                         ],
                       ),
                    );
                 }
                 return const SizedBox.shrink();
              }),
              const SizedBox(height: 48), // Padding bawah mencegah mentok
            ],
          ),
        ),
      ),
    );
  }
}
