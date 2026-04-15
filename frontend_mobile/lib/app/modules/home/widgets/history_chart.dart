import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:intl/intl.dart';
import 'package:fl_chart/fl_chart.dart';
import '../controllers/home_controller.dart';

class HistoryChart extends GetView<HomeController> {
  final NumberFormat currencyFormatter;

  const HistoryChart({Key? key, required this.currencyFormatter})
    : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Text(
          'Visualisasi Historis',
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: Colors.black87,
          ),
        ),
        const SizedBox(height: 16),
        Obx(() {
          if (controller.historiHarga.isEmpty) {
            return const SizedBox();
          }

          List<FlSpot> spots = [];
          for (int i = 0; i < controller.historiHarga.length; i++) {
            spots.add(FlSpot(i.toDouble(), controller.historiHarga[i]));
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
              : spots.map((s) => s.y).reduce((a, b) => a < b ? a : b);
          double maxY = spots.isEmpty
              ? 100
              : spots.map((s) => s.y).reduce((a, b) => a > b ? a : b);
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
                    maxX: spots.isNotEmpty ? (spots.length - 1).toDouble() : 7,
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
                          getDotPainter: (spot, percent, barData, index) {
                            if (index == spots.length - 1 &&
                                controller.predictedPrice.value != null) {
                              return FlDotCirclePainter(
                                radius: 6,
                                color: Colors.green[600]!,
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
                      bottomTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false),
                      ),
                      topTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false),
                      ),
                      rightTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false),
                      ),
                      leftTitles: AxisTitles(
                        sideTitles: SideTitles(
                          showTitles: true,
                          reservedSize: 45,
                          getTitlesWidget: (value, meta) {
                            if (value == minY || value == maxY) {
                              return const SizedBox.shrink();
                            }
                            return Padding(
                              padding: const EdgeInsets.only(right: 8.0),
                              child: Text(
                                (value / 1000).toStringAsFixed(0) + 'k',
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
                                spot.spotIndex == spots.length - 1 &&
                                controller.predictedPrice.value != null;
                            return LineTooltipItem(
                              isPrediction ? 'Prediksi Besok\n' : 'Historis\n',
                              TextStyle(
                                color: isPrediction
                                    ? Colors.green[300]
                                    : Colors.red[200],
                                fontWeight: FontWeight.bold,
                                fontSize: 12,
                              ),
                              children: [
                                TextSpan(
                                  text: currencyFormatter.format(spot.y),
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
        }),
      ],
    );
  }
}
