import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:intl/intl.dart';
import '../controllers/home_controller.dart';

class HistoryList extends GetView<HomeController> {
  final NumberFormat currencyFormatter;

  const HistoryList({Key? key, required this.currencyFormatter}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Obx(() {
      if (controller.historiHarga.isEmpty) {
        return const SizedBox();
      }
      return ListView.builder(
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
      );
    });
  }
}
