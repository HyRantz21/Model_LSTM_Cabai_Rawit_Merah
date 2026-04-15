import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:intl/intl.dart';
import 'package:fl_chart/fl_chart.dart';
import '../controllers/home_controller.dart';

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
                Container(
                  decoration: BoxDecoration(
                    boxShadow: [
                      BoxShadow(
                        color: Colors.red.withOpacity(0.15),
                        blurRadius: 20,
                        spreadRadius: -5,
                        offset: const Offset(0, 5),
                      ),
                    ],
                  ),
                  child: Card(
                    elevation: 0,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(20),
                      side: BorderSide(color: Colors.red[100]!, width: 2),
                    ),
                    color: Colors.white,
                    child: Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 24.0,
                        vertical: 32.0,
                      ),
                      child: Column(
                        children: [
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 16,
                              vertical: 8,
                            ),
                            decoration: BoxDecoration(
                              color: Colors.red[50],
                              borderRadius: BorderRadius.circular(20),
                            ),
                            child: const Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Icon(
                                  Icons.show_chart,
                                  color: Colors.red,
                                  size: 18,
                                ),
                                SizedBox(width: 8),
                                Text(
                                  'Prediksi Harga Besok',
                                  style: TextStyle(
                                    fontSize: 14,
                                    color: Colors.red,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(height: 24),
                          controller.isLoading.value
                              ? const SizedBox(
                                  height: 44,
                                  width: 44,
                                  child: CircularProgressIndicator(
                                    color: Colors.red,
                                  ),
                                )
                              : Text(
                                  controller.predictedPrice.value != null
                                      ? currencyFormatter.format(
                                          controller.predictedPrice.value,
                                        )
                                      : '-',
                                  style: const TextStyle(
                                    fontSize: 38,
                                    fontWeight: FontWeight.w900,
                                    color: Colors.black87,
                                    letterSpacing: -1,
                                  ),
                                ),
                        ],
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 16),

                // SECTION: SIMULASI PREDIKSI
                const Text(
                  'Simulasi Prediksi',
                  style: TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Colors.black87,
                  ),
                ),
                const SizedBox(height: 16),
                Card(
                  elevation: 0,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                    side: BorderSide(color: Colors.grey[200]!),
                  ),
                  color: Colors.white,
                  child: Padding(
                    padding: const EdgeInsets.all(20.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        const Text(
                          'Masukkan Harga Cabai Hari Ini (Rp)',
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            color: Colors.black54,
                          ),
                        ),
                        const SizedBox(height: 12),
                        TextField(
                          controller: controller.hargaController,
                          keyboardType: TextInputType.number,
                          decoration: InputDecoration(
                            prefixText: 'Rp ',
                            filled: true,
                            fillColor: Colors.grey[50],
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
                              borderSide: BorderSide(
                                color: Colors.red[300]!,
                                width: 2,
                              ),
                            ),
                            contentPadding: const EdgeInsets.symmetric(
                              horizontal: 16,
                              vertical: 16,
                            ),
                          ),
                          style: const TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 20),
                        ElevatedButton(
                          onPressed: () =>
                              controller.fetchInteractivePrediction(),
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
                            'Hitung Prediksi',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 40),

                // 2. Section Visualisasi Historis
                const Text(
                  'Visualisasi Historis',
                  style: TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Colors.black87,
                  ),
                ),
                const SizedBox(height: 16),

                // --- LINE CHART --
                if (controller.historiHarga.isNotEmpty)
                  Builder(
                    builder: (context) {
                      List<FlSpot> spots = [];
                      for (int i = 0; i < controller.historiHarga.length; i++) {
                        spots.add(
                          FlSpot(i.toDouble(), controller.historiHarga[i]),
                        );
                      }
                      if (controller.predictedPrice.value != null &&
                          controller.historiHarga.isNotEmpty) {
                        spots.add(
                          FlSpot(
                            controller.historiHarga.length.toDouble(),
                            controller.predictedPrice.value!,
                          ),
                        );
                      }

                      double minY = spots.isEmpty
                          ? 0
                          : spots
                                .map((s) => s.y)
                                .reduce((a, b) => a < b ? a : b);
                      double maxY = spots.isEmpty
                          ? 100
                          : spots
                                .map((s) => s.y)
                                .reduce((a, b) => a > b ? a : b);
                      double range = maxY - minY;
                      if (range == 0) range = 1000;
                      minY = minY - (range * 0.1);
                      maxY = maxY + (range * 0.1);

                      return Card(
                        elevation: 0,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(16),
                          side: BorderSide(color: Colors.grey[200]!),
                        ),
                        color: Colors.white,
                        child: Padding(
                          padding: const EdgeInsets.all(20.0),
                          child: AspectRatio(
                            aspectRatio: 1.5,
                            child: LineChart(
                              LineChartData(
                                minX: 0,
                                maxX: spots.isNotEmpty
                                    ? (spots.length - 1).toDouble()
                                    : 7,
                                minY: minY,
                                maxY: maxY,
                                lineBarsData: [
                                  LineChartBarData(
                                    spots: spots,
                                    isCurved: true,
                                    color: Colors.red[600],
                                    barWidth: 3,
                                    isStrokeCapRound: true,
                                    dotData: FlDotData(
                                      show: true,
                                      getDotPainter:
                                          (spot, percent, barData, index) {
                                            // Titik prediksi besok (index terakhir jika predictedPrice ada)
                                            if (index == spots.length - 1 &&
                                                controller
                                                        .predictedPrice
                                                        .value !=
                                                    null) {
                                              return FlDotCirclePainter(
                                                radius: 6, // Lebih besar
                                                color: Colors
                                                    .green[600]!, // Warna hijau
                                                strokeWidth: 2,
                                                strokeColor: Colors.white,
                                              );
                                            }
                                            return FlDotCirclePainter(
                                              radius: 4,
                                              color: Colors.red[600]!,
                                              strokeWidth: 1.5,
                                              strokeColor: Colors.white,
                                            );
                                          },
                                    ),
                                    belowBarData: BarAreaData(
                                      show: true,
                                      color: Colors.red.withOpacity(0.1),
                                    ),
                                  ),
                                ],
                                titlesData: FlTitlesData(
                                  bottomTitles: AxisTitles(
                                    sideTitles: SideTitles(showTitles: false),
                                  ),
                                  topTitles: AxisTitles(
                                    sideTitles: SideTitles(showTitles: false),
                                  ),
                                  rightTitles: AxisTitles(
                                    sideTitles: SideTitles(showTitles: false),
                                  ),
                                  leftTitles: AxisTitles(
                                    sideTitles: SideTitles(
                                      showTitles: true,
                                      reservedSize: 45,
                                      getTitlesWidget: (value, meta) {
                                        if (value == minY || value == maxY)
                                          return const SizedBox.shrink();
                                        return Padding(
                                          padding: const EdgeInsets.only(
                                            right: 8.0,
                                          ),
                                          child: Text(
                                            (value / 1000).toStringAsFixed(0) +
                                                'k',
                                            style: TextStyle(
                                              color: Colors.grey[600],
                                              fontSize: 10,
                                            ),
                                            textAlign: TextAlign.right,
                                          ),
                                        );
                                      },
                                    ),
                                  ),
                                ),
                                gridData: FlGridData(
                                  show: true,
                                  drawVerticalLine: false,
                                  getDrawingHorizontalLine: (value) => FlLine(
                                    color: Colors.grey[200],
                                    strokeWidth: 1,
                                    dashArray: [5, 5],
                                  ),
                                ),
                                borderData: FlBorderData(show: false),
                                lineTouchData: LineTouchData(
                                  touchTooltipData: LineTouchTooltipData(
                                    getTooltipColor: (_) => Colors.black87,
                                    getTooltipItems: (touchedSpots) {
                                      return touchedSpots.map((spot) {
                                        bool isPrediction =
                                            spot.spotIndex ==
                                                spots.length - 1 &&
                                            controller.predictedPrice.value !=
                                                null;
                                        return LineTooltipItem(
                                          isPrediction
                                              ? 'Prediksi Besok\n'
                                              : 'Historis\n',
                                          TextStyle(
                                            color: isPrediction
                                                ? Colors.green[300]
                                                : Colors.red[200],
                                            fontWeight: FontWeight.bold,
                                            fontSize: 12,
                                          ),
                                          children: [
                                            TextSpan(
                                              text: currencyFormatter.format(
                                                spot.y,
                                              ),
                                              style: const TextStyle(
                                                color: Colors.white,
                                                fontWeight: FontWeight.normal,
                                              ),
                                            ),
                                          ],
                                        );
                                      }).toList();
                                    },
                                  ),
                                ),
                              ),
                            ),
                          ),
                        ),
                      );
                    },
                  ),
                const SizedBox(height: 16),

                // ListView untuk list 7 hari terakhir
                ListView.builder(
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  itemCount: controller.historiHarga.length,
                  itemBuilder: (context, index) {
                    final isToday = index == controller.historiHarga.length - 1;
                    return Card(
                      margin: const EdgeInsets.only(bottom: 12),
                      elevation: 0,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                        side: BorderSide(color: Colors.grey[200]!),
                      ),
                      color: Colors.white,
                      child: ListTile(
                        leading: CircleAvatar(
                          backgroundColor: isToday
                              ? Colors.red[100]
                              : Colors.grey[100],
                          child: Icon(
                            isToday ? Icons.today : Icons.history,
                            color: isToday ? Colors.red : Colors.grey[600],
                            size: 20,
                          ),
                        ),
                        title: Text(
                          isToday
                              ? 'Hari Ini (H-0)'
                              : 'Dinamis (H-${controller.historiHarga.length - 1 - index})',
                          style: TextStyle(
                            fontWeight: isToday
                                ? FontWeight.bold
                                : FontWeight.w500,
                            color: isToday ? Colors.red[800] : Colors.black87,
                          ),
                        ),
                        trailing: Text(
                          currencyFormatter.format(
                            controller.historiHarga[index],
                          ),
                          style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    );
                  },
                ),

                const SizedBox(height: 32),
              ],
            ),
          ),
        );
      }),
    );
  }
}
