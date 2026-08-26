package com.example.houseprice

import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL


object HousePriceApi {
    // Android Emulator truy cập máy host qua 10.0.2.2.
    // Với thiết bị thật, thay bằng IP LAN hoặc URL HTTPS của API.
    private const val PREDICT_URL = "http://10.0.2.2:8000/predict"

    fun predict(input: HouseInput): Double = requestPrediction(input).getDouble("price")

    // Dùng hàm này khi màn hình Mobile cần hiển thị thêm Knowledge Graph và kịch bản vay.
    fun predictDetails(input: HouseInput): HousePrediction {
        val response = requestPrediction(input)
        val graph = response.getJSONObject("knowledge_graph")
        val financing = response.getJSONObject("financing_scenario")
        return HousePrediction(
            price = response.getDouble("price"),
            model = response.getString("model"),
            knowledgeNodeCount = graph.getJSONArray("nodes").length(),
            knowledgeEdgeCount = graph.getJSONArray("edges").length(),
            estimatedMonthlyPaymentMillion = financing.getDouble("estimated_monthly_payment_million"),
            disclaimer = response.getString("financial_disclaimer"),
        )
    }

    private fun requestPrediction(input: HouseInput): JSONObject {
        val payload = JSONObject().apply {
            put("Area", input.area)
            put("Frontage", input.frontage)
            put("Access Road", input.accessRoad)
            put("Floors", input.floors)
            put("Bedrooms", input.bedrooms)
            put("Bathrooms", input.bathrooms)
            put("House direction", input.houseDirection)
            put("Balcony direction", input.balconyDirection)
            put("Legal status", input.legalStatus)
            put("Furniture state", input.furnitureState)
            input.city?.takeIf { it.isNotBlank() }?.let { put("City", it) }
            input.district?.takeIf { it.isNotBlank() }?.let { put("District", it) }
            input.ward?.takeIf { it.isNotBlank() }?.let { put("Ward", it) }
        }

        val connection = URL(PREDICT_URL).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "POST"
            connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8")
            connection.connectTimeout = 10_000
            connection.readTimeout = 10_000
            connection.doOutput = true
            connection.outputStream.bufferedWriter(Charsets.UTF_8).use {
                it.write(payload.toString())
            }

            val responseText = (if (connection.responseCode in 200..299) {
                connection.inputStream
            } else {
                connection.errorStream
            }).bufferedReader().use { it.readText() }
            val response = JSONObject(responseText)

            if (!response.optBoolean("success")) {
                throw IllegalStateException(response.optString("error", "Dự đoán thất bại"))
            }
            return response
        } finally {
            connection.disconnect()
        }
    }
}


data class HouseInput(
    val area: Double,
    val frontage: Double,
    val accessRoad: Double,
    val floors: Double,
    val bedrooms: Double,
    val bathrooms: Double,
    val houseDirection: String,
    val balconyDirection: String,
    val legalStatus: String,
    val furnitureState: String,
    val city: String? = null,
    val district: String? = null,
    val ward: String? = null,
)


data class HousePrediction(
    val price: Double,
    val model: String,
    val knowledgeNodeCount: Int,
    val knowledgeEdgeCount: Int,
    val estimatedMonthlyPaymentMillion: Double,
    val disclaimer: String,
)
