<template>
  <div
    v-if="show"
    class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full flex items-center justify-center"
    @click.self="close"
  >
    <div class="relative mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
      <div class="mt-3 text-center">
        <h3 class="text-lg leading-6 font-medium text-gray-900">
          {{ selectOnly ? "選擇股票" : "加入自選股" }}
        </h3>
        <div class="mt-2 px-7 py-3">
          <input
            v-model.trim="stockCode"
            type="text"
            placeholder="請輸入股票代號"
            class="w-full px-3 py-2 text-gray-700 border rounded-lg focus:outline-none"
            @keyup.enter="handleCheckStock"
          />
          <p v-if="isLoading" class="text-sm text-gray-500 mt-2">查詢中...</p>
          <p v-if="errorMessage" class="text-sm text-red-500 mt-2">
            {{ errorMessage }}
          </p>
          <div v-if="foundStock" class="mt-4 text-left">
            <p class="text-sm text-gray-800">
              <span class="font-bold">代號:</span> {{ foundStock.stock_code }}
            </p>
            <p class="text-sm text-gray-800">
              <span class="font-bold">名稱:</span> {{ foundStock.stock_name }}
            </p>
            <p class="text-sm text-gray-800">
              <span class="font-bold">市場:</span> {{ foundStock.trade_market }}
            </p>
          </div>
        </div>
        <div class="items-center px-4 py-3">
          <button
            @click="handleCheckStock"
            :disabled="isLoading"
            class="px-4 py-2 bg-blue-500 text-white text-base font-medium rounded-md w-auto shadow-sm hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-300 disabled:bg-gray-400"
          >
            查詢
          </button>
          <button
            @click="handlePrimaryAction"
            :disabled="!foundStock || isAdding"
            class="px-4 py-2 ml-2 bg-green-500 text-white text-base font-medium rounded-md w-auto shadow-sm hover:bg-green-600 focus:outline-none focus:ring-2 focus:ring-green-300 disabled:bg-gray-400"
          >
            <template v-if="selectOnly">{{
              isAdding ? "選取中..." : "選取"
            }}</template>
            <template v-else>{{ isAdding ? "加入中..." : "加入" }}</template>
          </button>
          <button
            @click="close"
            class="px-4 py-2 ml-2 bg-gray-300 text-gray-800 text-base font-medium rounded-md w-auto shadow-sm hover:bg-gray-400 focus:outline-none"
          >
            關閉
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";

const props = defineProps({
  show: Boolean,
  selectOnly: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["close", "stock-added", "stock-selected"]);

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const stockCode = ref("");
const isLoading = ref(false);
const isAdding = ref(false);
const errorMessage = ref("");
const foundStock = ref(null);

watch(stockCode, () => {
  foundStock.value = null;
  errorMessage.value = "";
});

const handleCheckStock = async () => {
  if (!stockCode.value) {
    errorMessage.value = "請輸入股票代號";
    return;
  }
  isLoading.value = true;
  errorMessage.value = "";
  foundStock.value = null;

  try {
    const token = localStorage.getItem("authToken");
    if (!token) {
      errorMessage.value = "請先登入";
      return;
    }
    const response = await fetch(
      `${apiBase}/api/twstock/stock_info/${stockCode.value}`,
      {
        headers: { Authorization: `Bearer ${token}` },
      },
    );

    if (!response.ok) {
      if (response.status === 404) {
        throw new Error(`找不到此股票代號: ${stockCode.value}`);
      }
      throw new Error("查詢時發生錯誤");
    }
    const data = await response.json();
    foundStock.value = data;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    isLoading.value = false;
  }
};

const handlePrimaryAction = async () => {
  if (props.selectOnly) {
    handleSelectStock();
  } else {
    await handleAddStock();
  }
};

const handleSelectStock = () => {
  if (!foundStock.value) return;
  emit("stock-selected", foundStock.value);
  close();
};

const handleAddStock = async () => {
  if (!foundStock.value) return;

  isAdding.value = true;
  errorMessage.value = "";

  try {
    const token = localStorage.getItem("authToken");
    const response = await fetch(`${apiBase}/users/me/favorites`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ stock_code: foundStock.value.stock_code }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "加入失敗");
    }

    emit("stock-added");
    close();
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    isAdding.value = false;
  }
};

const close = () => {
  stockCode.value = "";
  isLoading.value = false;
  isAdding.value = false;
  errorMessage.value = "";
  foundStock.value = null;
  emit("close");
};
</script>
