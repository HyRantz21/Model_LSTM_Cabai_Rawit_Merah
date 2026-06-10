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

  // Fungsi pembantu untuk mengubah Judul AppBar sesuai Tab
  String _getAppBarTitle(int index) {
    switch (index) {
      case 0:
        return 'Dashboard Harga Cabai';
      case 1:
        return 'Simulasi Prediksi';
      case 2:
        return 'Informasi Sistem';
      default:
        return 'Aplikasi Prediksi';
    }
  }

  @override
  Widget build(BuildContext context) {
    final currencyFormatter = NumberFormat.currency(
      locale: 'id_ID',
      symbol: 'Rp ',
      decimalDigits: 0,
    );

    return Scaffold(
      backgroundColor: Colors.grey[50],
      appBar: AppBar(
        title: Obx(
          () => Text(
            _getAppBarTitle(controller.currentIndex.value),
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
        ),
        centerTitle: true,
        elevation: 0,
        backgroundColor: Colors.red[600],
        foregroundColor: Colors.white,
      ),
      body: Obx(() {
        // Konten Loading Spinner Global
        if (controller.isLoading.value && controller.historiHarga.isEmpty) {
          return const Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                CircularProgressIndicator(color: Colors.red),
                SizedBox(height: 16),
                Text(
                  'Mengambil Data Server...',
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

        // Tiga Halaman Terpisah menggunakan IndexedStack agar state tidak hilang saat pindah tab
        return IndexedStack(
          index: controller.currentIndex.value,
          children: [
            _buildDashboardTab(currencyFormatter),
            _buildPredictionTab(currencyFormatter),
            _buildInfoTab(),
          ],
        );
      }),

      // Bottom Navigation Bar
      bottomNavigationBar: Obx(
        () => Container(
          decoration: BoxDecoration(
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.05),
                blurRadius: 10,
                offset: const Offset(0, -5),
              ),
            ],
          ),
          child: BottomNavigationBar(
            currentIndex: controller.currentIndex.value,
            onTap: controller.changeTab,
            selectedItemColor: Colors.red[600],
            unselectedItemColor: Colors.grey[500],
            backgroundColor: Colors.white,
            elevation: 0,
            type: BottomNavigationBarType.fixed,
            items: const [
              BottomNavigationBarItem(
                icon: Icon(Icons.dashboard_outlined),
                activeIcon: Icon(Icons.dashboard),
                label: 'Dashboard',
              ),
              BottomNavigationBarItem(
                icon: Icon(Icons.online_prediction_outlined),
                activeIcon: Icon(Icons.online_prediction),
                label: 'Prediksi',
              ),
              BottomNavigationBarItem(
                icon: Icon(Icons.info_outline),
                activeIcon: Icon(Icons.info),
                label: 'Info',
              ),
            ],
          ),
        ),
      ),
    );
  }

  // ==========================================
  // WIDGET UNTUK TAB 1: DASHBOARD
  // ==========================================
  Widget _buildDashboardTab(NumberFormat formatter) {
    return RefreshIndicator(
      onRefresh: controller.fetchHistory,
      color: Colors.red,
      child: SingleChildScrollView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 24.0),
        child: Obx(() {
          if (controller.historiHarga.isEmpty) {
            return const SizedBox();
          }

          // --- LOGIKA KALKULASI UNTUK HIGHLIGHT ---
          final hargaHariIni = controller.historiHarga.last;
          final hargaKemarin = controller.historiHarga.length > 1
              ? controller.historiHarga[controller.historiHarga.length - 2]
              : hargaHariIni;
          final selisih = hargaHariIni - hargaKemarin;
          final persentase = hargaKemarin > 0
              ? (selisih / hargaKemarin) * 100
              : 0.0;

          final isNaik = selisih > 0;
          final isTurun = selisih < 0;

          // Warna: Merah jika harga naik (buruk bagi konsumen), Hijau jika turun (baik)
          final statusColor = isNaik
              ? Colors.red[600]
              : (isTurun ? Colors.green[600] : Colors.grey[600]);
          final statusIcon = isNaik
              ? Icons.trending_up
              : (isTurun ? Icons.trending_down : Icons.trending_flat);
          final statusText = isNaik ? 'Naik' : (isTurun ? 'Turun' : 'Stabil');

          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // 1. KARTU HIGHLIGHT HARGA HARI INI
              Container(
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    colors: [Colors.red[700]!, Colors.red[500]!],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                  borderRadius: BorderRadius.circular(20),
                  boxShadow: [
                    BoxShadow(
                      color: Colors.red.withOpacity(0.3),
                      blurRadius: 15,
                      offset: const Offset(0, 8),
                    ),
                  ],
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Harga Cabai Resmi (Hari Ini)',
                      style: TextStyle(
                        color: Colors.white70,
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      formatter.format(hargaHariIni),
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 36,
                        fontWeight: FontWeight.bold,
                        letterSpacing: -1,
                      ),
                    ),
                    const SizedBox(height: 16),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(statusIcon, color: statusColor, size: 16),
                          const SizedBox(width: 6),
                          Text(
                            '$statusText ${formatter.format(selisih.abs())} (${persentase.abs().toStringAsFixed(1)}%)',
                            style: TextStyle(
                              color: statusColor,
                              fontWeight: FontWeight.bold,
                              fontSize: 13,
                            ),
                          ),
                          const SizedBox(width: 6),
                          const Text(
                            'dari kemarin',
                            style: TextStyle(
                              color: Colors.black54,
                              fontSize: 12,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 32),

              // 2. GRAFIK LINE CHART
              HistoryChart(currencyFormatter: formatter),
              const SizedBox(height: 16),

              // 3. KOTAK INSIGHT / ANALISIS OTOMATIS
              _buildInsightBox(formatter),
              const SizedBox(height: 32),

              // 4. DAFTAR HARGA HISTORIS
              const Text(
                'Rincian 7 Hari Terakhir',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Colors.black87,
                ),
              ),
              const SizedBox(height: 12),
              HistoryList(currencyFormatter: formatter),
              const SizedBox(height: 24),

              // 5. BANNER CTA PREDIKSI
              InkWell(
                onTap: () => controller.changeTab(1), // Lompat ke tab prediksi
                child: Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: Colors.red[50],
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(color: Colors.red[100]!),
                  ),
                  child: Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          shape: BoxShape.circle,
                        ),
                        child: Icon(
                          Icons.online_prediction,
                          color: Colors.red[600],
                        ),
                      ),
                      const SizedBox(width: 16),
                      const Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Ingin tahu harga besok?',
                              style: TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 16,
                                color: Colors.black87,
                              ),
                            ),
                            SizedBox(height: 4),
                            Text(
                              'Simulasikan dengan AI sekarang juga!',
                              style: TextStyle(
                                fontSize: 13,
                                color: Colors.black54,
                              ),
                            ),
                          ],
                        ),
                      ),
                      Icon(
                        Icons.arrow_forward_ios,
                        color: Colors.red[300],
                        size: 16,
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 32),
            ],
          );
        }),
      ),
    );
  }

  // WIDGET TAMBAHAN UNTUK MEMBUAT KOTAK INSIGHT
  Widget _buildInsightBox(NumberFormat formatter) {
    if (controller.historiHarga.isEmpty) return const SizedBox();

    double maxPrice = controller.historiHarga.reduce((a, b) => a > b ? a : b);
    double minPrice = controller.historiHarga.reduce((a, b) => a < b ? a : b);

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.grey[100],
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.grey[300]!),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.lightbulb_outline, color: Colors.amber[700]),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              'Insight Pasar: Dalam seminggu terakhir, harga tertinggi mencapai ${formatter.format(maxPrice)} dan harga terendah menyentuh angka ${formatter.format(minPrice)}.',
              style: const TextStyle(
                fontSize: 13,
                color: Colors.black87,
                height: 1.5,
              ),
            ),
          ),
        ],
      ),
    );
  }

  // ==========================================
  // WIDGET UNTUK TAB 2: PREDIKSI HARGA
  // ==========================================
  Widget _buildPredictionTab(NumberFormat formatter) {
    return SingleChildScrollView(
      padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 24.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          PredictionCard(currencyFormatter: formatter),
          const SizedBox(height: 32),
          const SimulationForm(),
          const SizedBox(height: 32),
        ],
      ),
    );
  }

  // ==========================================
  // WIDGET UNTUK TAB 3: INFORMASI APLIKASI
  // ==========================================
  Widget _buildInfoTab() {
    return SingleChildScrollView(
      padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 24.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _buildInfoCard(
            title: 'Tentang Aplikasi',
            icon: Icons.app_shortcut,
            content:
                'Aplikasi ini merupakan Purwarupa (Prototype) yang mengimplementasikan Algoritma Deep Learning Long Short-Term Memory (LSTM) untuk memprediksi pergerakan fluktuasi harga cabai rawit merah di Kota Denpasar.',
          ),
          const SizedBox(height: 16),
          _buildInfoCard(
            title: 'Kinerja Model AI',
            icon: Icons.memory,
            content:
                'Parameter: Window Size = 7 Hari | Neuron = 128 | Batch = 32\n\n'
                '✅ Evaluasi Data Uji (20%)\n'
                '• RMSE: Rp 4.120,76\n'
                '• MAE: Rp 2.212,32\n'
                '• MAPE: 3.75%\n'
                '• R-Squared: 0.9743\n\n'
                '✅ Evaluasi Data Validasi (10%)\n'
                '• RMSE: Rp 2.960,17\n'
                '• MAE: Rp 1.504,33\n'
                '• MAPE: 3.28%\n'
                '• R-Squared: 0.9495\n\n'
                '*Sumber Data: Pusat Informasi Harga Pangan Strategis (PIHPS) Nasional.',
          ),
          const SizedBox(height: 16),
          _buildInfoCard(
            title: 'Pengembang',
            icon: Icons.person,
            content:
                'I Ketut Sagita Narayana (2215354084)\n'
                'TRPL - Jurusan Teknologi Informasi\n'
                'Politeknik Negeri Bali',
          ),
          const SizedBox(height: 32),
        ],
      ),
    );
  }

  Widget _buildInfoCard({
    required String title,
    required IconData icon,
    required String content,
  }) {
    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(color: Colors.grey[200]!),
      ),
      color: Colors.white,
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: Colors.red[50],
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(icon, color: Colors.red[600], size: 24),
                ),
                const SizedBox(width: 16),
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    color: Colors.black87,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Text(
              content,
              style: const TextStyle(
                fontSize: 14,
                color: Colors.black54,
                height: 1.5,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
