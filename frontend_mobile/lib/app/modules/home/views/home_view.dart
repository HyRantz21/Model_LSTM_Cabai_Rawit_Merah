import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:intl/intl.dart';
import '../controllers/home_controller.dart';
import '../widgets/prediction_card.dart';
import '../widgets/simulation_form.dart';
import '../widgets/history_chart.dart';
import '../widgets/history_list.dart';

class HomeView extends GetView<HomeController> {
  const HomeView({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final currencyFormatter = NumberFormat.currency(
      locale: 'id_ID',
      symbol: 'Rp ',
      decimalDigits: 0,
    );

    return Scaffold(
      backgroundColor: Colors.grey[50], // Latar abu sangat lembut
      appBar: AppBar(
        title: const Text(
          'Dashboard Prediksi',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        centerTitle: true,
        elevation: 0,
        backgroundColor: Colors.red[600],
        foregroundColor: Colors.white,
      ),
      body: Obx(() {
        // Konten Loading Spinner
        if (controller.isLoading.value && controller.historiHarga.isEmpty) {
          return const Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                CircularProgressIndicator(color: Colors.red),
                SizedBox(height: 16),
                Text(
                  'Menganalisis Harga Cabai...',
                  style: TextStyle(color: Colors.grey),
                ),
              ],
            ),
          );
        }

        // Konten Error Fallback
        if (controller.errorMessage.value.isNotEmpty &&
            controller.historiHarga.isEmpty) {
          return Center(
            child: Padding(
              padding: const EdgeInsets.all(32.0),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error_outline, color: Colors.red, size: 60),
                  const SizedBox(height: 16),
                  Text(
                    controller.errorMessage.value,
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: Colors.red[800],
                      fontSize: 16,
                      height: 1.5,
                    ),
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton.icon(
                    onPressed: () => controller.fetchHistory(),
                    icon: const Icon(Icons.refresh),
                    label: const Text('Coba Lagi'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.red,
                      foregroundColor: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
          );
        }

        // Konten Dashboard Berhasil (Swipe down untuk Refresh)
        return RefreshIndicator(
          onRefresh: controller.fetchHistory,
          color: Colors.red,
          child: SingleChildScrollView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.symmetric(
              horizontal: 24.0,
              vertical: 32.0,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // 1. Kartu Prediksi Besok (Highlight Ekstra)
                PredictionCard(currencyFormatter: currencyFormatter),

                const SizedBox(height: 16),

                const SimulationForm(),

                const SizedBox(height: 40),

                HistoryChart(currencyFormatter: currencyFormatter),
                
                const SizedBox(height: 16),

                HistoryList(currencyFormatter: currencyFormatter),

                const SizedBox(height: 32),
              ],
            ),
          ),
        );
      }),
    );
  }
}
