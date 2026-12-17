<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen">
    <navbar />

    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0">
      <!-- 個人網站 / 共享網站 書籤頁籤（主框正上方左側） -->
      <div class="min-h-9 flex items-end gap-1 pl-2">
        <button
          @click="selectCategory('ALL')"
          :class="selectedCategory !== 'SHARED' ? 'bg-white text-blue-600 shadow-sm relative z-10 pb-2.5 -mb-px' : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-gray-800'"
          class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
        >
          {{ personalTabLabel }}
        </button>
        <button
          @click="selectCategory('SHARED')"
          :class="selectedCategory === 'SHARED' ? 'bg-white text-indigo-600 shadow-sm relative z-10 pb-2.5 -mb-px' : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-indigo-700'"
          class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
        >
          共享網站 ({{ sharedWebsitesTotal }})
        </button>
      </div>

      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl mb-8">
        <div class="flex flex-wrap items-center gap-3 mb-4">
          <h1 class="text-3xl font-extrabold text-gray-900">{{ pageTitle }}</h1>
          <span
            v-if="selectedCategory === 'SHARED'"
            class="px-2.5 py-1 text-xs font-semibold rounded-full bg-indigo-100 text-indigo-800"
          >
            他人分享
          </span>
        </div>

        <!-- Shared Mode Filter Bar -->
        <div v-if="selectedCategory === 'SHARED'" class="flex flex-wrap items-center gap-2 mb-6 pb-4 border-b border-gray-200">
          <button
            @click="selectedShareOwner = 'ALL'"
            :class="selectedShareOwner === 'ALL' ? 'bg-indigo-600 text-white' : 'bg-indigo-100 text-indigo-700 hover:bg-indigo-200'"
            class="px-3 py-1.5 rounded-full text-sm font-semibold transition"
          >
            全部分享者 ({{ sharedWebsitesTotal }})
          </button>
          <button
            v-for="ownerInfo in sharedOwners"
            :key="ownerInfo.owner"
            @click="selectedShareOwner = ownerInfo.owner"
            :class="selectedShareOwner === ownerInfo.owner ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
            class="px-3 py-1.5 rounded-full text-sm font-semibold transition"
          >
            來自 {{ ownerInfo.owner }} ({{ ownerInfo.count }})
          </button>
        </div>

        <!-- Personal Mode Category Quick Filter Tabs + Add Category -->
        <div v-else class="flex flex-wrap justify-between items-center gap-3 mb-6 pb-4 border-b border-gray-200">
          <div class="flex flex-wrap gap-2">
            <button
              @click="selectCategory('ALL')"
              :class="selectedCategory === 'ALL' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              全部<span v-if="!loading"> ({{ websites.length }})</span>
            </button>
            <button
              v-for="cat in categories"
              :key="cat"
              @click="selectCategory(cat)"
              :class="selectedCategory === cat ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              {{ cat }}<span v-if="!loading"> ({{ getWebsitesByCategory(cat).length }})</span>
            </button>
          </div>
          <div class="flex gap-2 items-center">
            <input v-model="newCategoryName" type="text" placeholder="新分類名稱" class="border rounded px-2 py-1 text-sm" @keyup.enter="addCategory">
            <button @click="addCategory" class="bg-green-500 hover:bg-green-600 text-white px-3 py-1 rounded text-sm font-bold">加入分類</button>
          </div>
        </div>

        <!-- Weblinks Section -->
        <div>
          <div class="flex flex-wrap justify-between items-center gap-3 mb-4">
            <h2 class="text-xl font-bold">
              {{ selectedCategory === 'SHARED' ? '他人分享的網站連結' : (selectedCategory === 'ALL' ? allSectionTitle : selectedCategory) }}
            </h2>
            <button
              v-if="selectedCategory !== 'SHARED'"
              @click="showAddForm = !showAddForm"
              class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-1.5 px-4 rounded text-sm transition inline-flex items-center gap-1"
            >
              <span>{{ showAddForm ? '收合新增連結' : '+ 新增連結' }}</span>
            </button>
          </div>

          <!-- Add New Link Form -->
          <div v-show="showAddForm && selectedCategory !== 'SHARED'" class="mb-6 border border-gray-300 p-6 rounded-lg bg-gray-50">
            <h3 class="text-lg font-bold mb-4">新增網站連結</h3>
            <form @submit.prevent="addWeblink" class="space-y-4">
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">網站名稱</label>
                <input v-model="newLinkTitle" type="text" placeholder="網站或頻道名稱" required
                       class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline">
              </div>
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">分類</label>
                <select v-model="newLinkCategory" class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline bg-white">
                  <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
                </select>
              </div>
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">網址 (URL)</label>
                <input v-model="newLinkUrl" type="url" placeholder="https://..." required
                       class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline">
              </div>
              <button type="submit" :disabled="saving"
                      class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded focus:outline-none focus:shadow-outline disabled:opacity-50">
                {{ saving ? '儲存中...' : '新增連結' }}
              </button>
            </form>
          </div>

          <div v-if="loading" class="text-gray-500 py-4">載入中...</div>

          <!-- Shared Websites View -->
          <div v-else-if="selectedCategory === 'SHARED'" class="space-y-6">
            <div v-if="filteredSharedGroups.length === 0" class="text-gray-600">目前沒有其他人分享網站給您。</div>
            <div v-for="group in filteredSharedGroups" :key="group.group_key" class="border border-indigo-200 rounded-lg overflow-hidden bg-white">
              <div
                @click="toggleCategory(group.group_key)"
                class="bg-indigo-50 px-4 py-3 flex flex-wrap justify-between items-center gap-2 cursor-pointer hover:bg-indigo-100 transition"
              >
                <div class="flex items-center gap-2">
                  <span class="px-2 py-0.5 text-xs font-bold rounded bg-indigo-600 text-white">來自 {{ group.owner }}</span>
                  <h3 class="text-lg font-bold text-gray-800">{{ group.title }} ({{ group.websites.length }})</h3>
                  <span
                    v-if="group.scope === 'category'"
                    :class="group.permission === 'edit' ? 'bg-green-100 text-green-800' : 'bg-gray-200 text-gray-700'"
                    class="px-2 py-0.5 text-xs font-semibold rounded"
                  >
                    {{ group.permission === 'edit' ? '可編輯' : '只讀' }}
                  </span>
                </div>
                <div class="flex items-center gap-2" @click.stop>
                  <button
                    v-if="group.scope === 'category' && group.websites.length > 0"
                    @click="openCopyModal('category', group)"
                    class="bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 font-semibold py-1 px-2.5 rounded text-xs transition"
                    title="複製此分類所有網站到我的網站"
                  >
                    複製分類到我的網站
                  </button>
                  <button
                    v-if="group.scope === 'category' && group.permission === 'edit'"
                    @click="toggleSharedAddForm(group.group_key)"
                    class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-1 px-3 rounded text-xs transition"
                  >
                    {{ addingSharedGroupKey === group.group_key ? '收合' : '+ 新增連結' }}
                  </button>
                  <svg @click="toggleCategory(group.group_key)" :class="{'rotate-180': !collapsedCategories[group.group_key]}" class="w-5 h-5 transform transition-transform cursor-pointer" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                  </svg>
                </div>
              </div>

              <!-- Shared Category Add Form -->
              <div v-if="addingSharedGroupKey === group.group_key" class="p-4 bg-gray-50 border-b border-gray-200">
                <h4 class="text-sm font-bold mb-3">新增連結至 {{ group.owner }} / {{ group.category }}</h4>
                <form @submit.prevent="addSharedWebsite(group)" class="flex flex-wrap gap-2 items-center">
                  <input v-model="sharedNewName" type="text" placeholder="網站名稱" required class="border rounded px-3 py-1.5 text-sm flex-1 min-w-[160px]" />
                  <input v-model="sharedNewUrl" type="url" placeholder="https://..." required class="border rounded px-3 py-1.5 text-sm flex-1 min-w-[220px]" />
                  <button type="button" @click="addingSharedGroupKey = null" class="px-3 py-1.5 border rounded text-gray-600 hover:bg-gray-100 text-sm">取消</button>
                  <button type="submit" :disabled="saving" class="px-4 py-1.5 bg-blue-500 hover:bg-blue-700 text-white rounded text-sm font-bold disabled:opacity-50">
                    {{ saving ? '儲存中...' : '新增' }}
                  </button>
                </form>
              </div>

              <ul v-show="!collapsedCategories[group.group_key]" class="divide-y divide-gray-200">
                <li v-if="group.websites.length === 0" class="p-4 text-gray-500 text-center text-sm italic">
                  此分享分類目前尚無連結。
                </li>
                <li v-for="site in group.websites" :key="`${site.owner}:${site.id}`" class="py-2.5 px-4 hover:bg-gray-50 transition">
                  <div v-if="editingSharedKey === `${site.owner}:${site.id}`" class="flex flex-wrap items-center gap-2">
                    <input v-model="sharedEditName" type="text" class="border rounded px-2 py-1 text-sm flex-1 min-w-[150px]" />
                    <input v-model="sharedEditUrl" type="url" class="border rounded px-2 py-1 text-sm flex-1 min-w-[220px]" />
                    <button @click="saveSharedEdit(site)" class="text-green-600 hover:text-green-800 text-sm font-semibold px-2">儲存</button>
                    <button @click="cancelSharedEdit" class="text-gray-500 hover:text-gray-700 text-sm font-semibold px-2">取消</button>
                  </div>
                  <div v-else class="flex items-center justify-between gap-3">
                    <a :href="site.url" target="_blank" rel="noopener noreferrer" class="flex items-center justify-between text-blue-600 hover:text-blue-800 font-semibold text-base flex-1 pr-4 min-w-0">
                      <span class="truncate">{{ site.name }}</span>
                      <span class="text-xs text-gray-500 font-normal shrink-0 ml-2">{{ site.domain }}</span>
                    </a>
                    <div class="flex items-center gap-2 shrink-0">
                      <span
                        v-if="group.scope === 'website'"
                        :class="site.permission === 'edit' ? 'bg-green-100 text-green-800' : 'bg-gray-200 text-gray-700'"
                        class="px-2 py-0.5 text-xs font-semibold rounded"
                      >
                        {{ site.permission === 'edit' ? '可編輯' : '只讀' }}
                      </span>
                      <button
                        @click="openCopyModal('website', group, site)"
                        class="text-xs font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 px-2 py-0.5 rounded transition"
                        title="複製此網站到我的網站"
                      >
                        複製到我的網站
                      </button>
                      <button v-if="site.permission === 'edit'" @click="startSharedEdit(site)" class="text-gray-400 hover:text-blue-600" title="Edit">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </li>
              </ul>
            </div>
          </div>

          <div v-else-if="websites.length === 0 && selectedCategory === 'ALL'" class="text-gray-600">尚無網站連結，點擊「+ 新增連結」開始建立！</div>

          <!-- Personal Websites by Category -->
          <div v-else class="space-y-4">
            <div v-for="(category, catIndex) in visibleCategories" :key="category" class="border border-gray-300 rounded-lg overflow-hidden">
              <!-- Category Header -->
              <div
                @click="toggleCategory(category)"
                class="bg-gray-200 px-4 py-3 flex justify-between items-center cursor-pointer hover:bg-gray-300 transition"
              >
                <div class="flex items-center gap-3">
                  <div v-if="selectedCategory === 'ALL' && category !== '其它'" class="flex flex-col items-center" @click.stop>
                    <button @click="moveCategoryUp(catIndex)" :disabled="catIndex === 0" class="text-gray-500 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-500 -mb-1" title="上移">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" clip-rule="evenodd" />
                      </svg>
                    </button>
                    <button @click="moveCategoryDown(catIndex)" :disabled="catIndex >= categories.length - 1 || categories[catIndex + 1] === '其它'" class="text-gray-500 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-500 -mt-1" title="下移">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                      </svg>
                    </button>
                  </div>
                  <div v-if="renamingCategory === category" class="flex items-center gap-2" @click.stop>
                    <input
                      v-model="renameCategoryInput"
                      type="text"
                      @keyup.enter="saveRenameCategory(category)"
                      @keyup.esc="cancelRenameCategory"
                      class="border rounded px-2 py-1 text-sm font-bold text-gray-800 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <button @click="saveRenameCategory(category)" :disabled="renamingSaving" class="px-2.5 py-1 bg-green-500 hover:bg-green-600 text-white rounded text-xs font-bold disabled:opacity-50">儲存</button>
                    <button @click="cancelRenameCategory" class="px-2.5 py-1 bg-gray-400 hover:bg-gray-500 text-white rounded text-xs font-bold">取消</button>
                  </div>
                  <div v-else class="flex items-center gap-2">
                    <h3 class="text-lg font-bold text-gray-800">{{ category }} ({{ getWebsitesByCategory(category).length }})</h3>
                    <button
                      v-if="category !== '其它'"
                      @click.stop="startRenameCategory(category)"
                      class="text-gray-500 hover:text-blue-600 p-1 rounded transition"
                      title="重新命名分類"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                      </svg>
                    </button>
                    <button
                      @click.stop="openShareModal('category', category, null, category)"
                      class="text-gray-500 hover:text-indigo-600 p-1 rounded transition inline-flex items-center gap-1"
                      title="分享此分類"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
                      </svg>
                      <span v-if="getCategoryShareCount(category) > 0" class="text-xs font-semibold text-indigo-700 bg-indigo-100 px-1.5 py-0.5 rounded">
                        已分享 ({{ getCategoryShareCount(category) }})
                      </span>
                    </button>
                    <button
                      v-if="category !== '其它'"
                      @click.stop="openDeleteCategoryModal(category)"
                      class="text-gray-500 hover:text-red-600 p-1 rounded transition"
                      title="刪除分類"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </button>
                  </div>
                </div>
                <svg :class="{'rotate-180': !collapsedCategories[category]}" class="w-5 h-5 transform transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                </svg>
              </div>

              <!-- Category Content -->
              <ul v-show="!collapsedCategories[category]" class="divide-y divide-gray-200">
                <li v-if="getWebsitesByCategory(category).length === 0" class="p-4 text-gray-500 text-center text-sm italic">
                  此分類目前沒有連結。
                </li>
                <li v-for="(site, idx) in getWebsitesByCategory(category)" :key="site.id" class="py-2 px-4 hover:bg-gray-50 transition flex items-center gap-3">
                  <div class="flex items-center gap-0.5">
                    <button @click="moveSiteInCategory(category, idx, -1)" :disabled="idx === 0" class="text-gray-400 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-400 p-0.5" title="上移">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" clip-rule="evenodd" />
                      </svg>
                    </button>
                    <button @click="moveSiteInCategory(category, idx, 1)" :disabled="idx === getWebsitesByCategory(category).length - 1" class="text-gray-400 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-400 p-0.5" title="下移">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                      </svg>
                    </button>
                  </div>

                  <div v-if="editingSiteId === site.id" class="flex-1 flex flex-wrap items-center gap-2">
                    <input v-model="editTitleValue" type="text" placeholder="網站名稱" class="border rounded px-2 py-1 text-sm flex-1 min-w-[140px]" @keyup.enter="saveEdit(site)" />
                    <input v-model="editUrlValue" type="url" placeholder="https://..." class="border rounded px-2 py-1 text-sm flex-1 min-w-[200px]" @keyup.enter="saveEdit(site)" />
                    <select v-model="editCategoryValue" class="border rounded px-2 py-1 text-sm bg-white">
                      <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
                    </select>
                    <button @click="saveEdit(site)" class="text-green-600 hover:text-green-800" title="Save">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                      </svg>
                    </button>
                    <button @click="cancelEdit" class="text-red-600 hover:text-red-800" title="Cancel">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </div>

                  <div v-else class="flex-1 flex items-center justify-between min-w-0">
                    <a :href="site.url" target="_blank" rel="noopener noreferrer" class="flex items-center justify-between text-blue-600 hover:text-blue-800 font-semibold text-base w-full pr-4 min-w-0">
                      <span class="truncate">{{ site.name }}</span>
                      <span class="text-xs text-gray-500 font-normal shrink-0 ml-2">{{ site.domain }}</span>
                    </a>

                    <div class="flex items-center gap-2 shrink-0">
                      <span v-if="getWebsiteShareCount(site.id) > 0" class="text-xs font-semibold text-indigo-700 bg-indigo-100 px-1.5 py-0.5 rounded">
                        已分享 ({{ getWebsiteShareCount(site.id) }})
                      </span>
                      <button @click="openShareModal('website', null, site.id, site.name)" class="text-gray-400 hover:text-indigo-600" title="分享此連結">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
                        </svg>
                      </button>
                      <button @click="startEdit(site)" class="text-gray-400 hover:text-blue-600" title="Edit">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                        </svg>
                      </button>
                      <button @click="deleteSite(site)" class="text-gray-400 hover:text-red-600" title="Delete">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- Share Settings Modal -->
    <div v-if="shareModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeShareModal">
      <div class="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-bold text-gray-900">
            分享{{ shareModalScope === 'category' ? '分類' : '連結' }}：{{ shareModalLabel }}
          </h3>
          <button @click="closeShareModal" class="text-gray-400 hover:text-gray-600 text-xl font-bold">&times;</button>
        </div>

        <div v-if="shareCandidatesError" class="mb-3 text-xs text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
          {{ shareCandidatesError }}
        </div>

        <div class="flex gap-2 mb-5">
          <select v-model="shareTargetUser" class="border rounded px-3 py-2 text-sm flex-1 bg-white">
            <option value="" disabled>選擇使用者</option>
            <option v-for="u in shareCandidates" :key="u" :value="u">{{ u }}</option>
          </select>
          <select v-model="sharePermission" class="border rounded px-2 py-2 text-sm bg-white">
            <option value="read">只讀</option>
            <option value="edit">可編輯</option>
          </select>
          <button
            @click="addShare"
            :disabled="!shareTargetUser || shareSaving"
            class="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded text-sm font-bold disabled:opacity-50"
          >
            分享
          </button>
        </div>

        <div class="border-t pt-4">
          <h4 class="text-sm font-semibold text-gray-700 mb-2">目前已分享名單</h4>
          <div v-if="currentModalShares.length === 0" class="text-sm text-gray-500 italic">尚未分享給任何使用者</div>
          <ul v-else class="space-y-2 max-h-56 overflow-y-auto">
            <li v-for="s in currentModalShares" :key="s.id" class="flex justify-between items-center bg-gray-50 px-3 py-2 rounded border">
              <span class="font-medium text-gray-800 text-sm">{{ s.target_user }}</span>
              <div class="flex items-center gap-2">
                <select
                  :value="s.permission"
                  @change="(e) => updateSharePermission(s, e.target.value)"
                  class="border rounded px-2 py-1 text-xs bg-white"
                >
                  <option value="read">只讀</option>
                  <option value="edit">可編輯</option>
                </select>
                <button @click="removeShare(s.id)" class="text-red-500 hover:text-red-700 text-xs font-semibold">取消</button>
              </div>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <!-- 刪除分類確認 Modal -->
    <div v-if="deleteCategoryModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeDeleteCategoryModal">
      <div class="bg-white rounded-xl shadow-2xl max-w-md w-full p-6 space-y-4">
        <div class="flex justify-between items-center border-b pb-3">
          <h3 class="text-lg font-bold text-gray-900">刪除分類</h3>
          <button @click="closeDeleteCategoryModal" class="text-gray-400 hover:text-gray-600 font-bold text-xl">&times;</button>
        </div>
        <div class="text-sm text-gray-700 space-y-2">
          <p>
            目標分類：<span class="font-bold text-gray-900">{{ deleteCategoryTarget }}</span>
            <span class="text-gray-500">（共 {{ deleteCategorySiteCount }} 筆連結）</span>
          </p>
          <p v-if="deleteCategorySiteCount === 0" class="text-gray-600">此分類目前沒有連結，確定要刪除嗎？</p>
          <div v-else class="bg-gray-50 border rounded-lg p-3 space-y-2">
            <p class="font-semibold text-gray-800 text-xs">請選擇此分類下連結的處理方式：</p>
            <label class="flex items-start gap-2 cursor-pointer">
              <input type="radio" v-model="deleteCategoryMode" value="move_to_other" class="mt-0.5" />
              <span>將這 {{ deleteCategorySiteCount }} 筆連結移至「其它」分類（保留連結）</span>
            </label>
            <label class="flex items-start gap-2 cursor-pointer text-red-700">
              <input type="radio" v-model="deleteCategoryMode" value="delete_websites" class="mt-0.5" />
              <span>連同這 {{ deleteCategorySiteCount }} 筆連結一併永久刪除</span>
            </label>
          </div>
        </div>
        <div class="flex justify-end gap-2 pt-2 border-t">
          <button @click="closeDeleteCategoryModal" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold">取消</button>
          <button
            @click="confirmDeleteCategory"
            :disabled="deletingCategorySaving"
            class="px-4 py-2 rounded-lg bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ deletingCategorySaving ? '刪除中...' : '確認刪除' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 複製分享網站到我的網站 Modal -->
    <div v-if="copyModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeCopyModal">
      <div class="bg-white rounded-xl shadow-2xl max-w-md w-full p-6 space-y-4">
        <div class="flex justify-between items-center border-b pb-3">
          <h3 class="text-lg font-bold text-gray-900">
            {{ copyModalScope === 'category' ? '複製分享分類到我的網站' : '複製分享連結到我的網站' }}
          </h3>
          <button @click="closeCopyModal" class="text-gray-400 hover:text-gray-600 font-bold text-xl">&times;</button>
        </div>
        <div class="text-sm text-gray-700 space-y-1 bg-indigo-50 border border-indigo-100 rounded-lg p-3">
          <div>分享者：<span class="font-bold text-indigo-800">{{ copySourceGroup?.owner }}</span></div>
          <div v-if="copyModalScope === 'category'">
            來源分類：<span class="font-bold text-gray-900">{{ copySourceGroup?.category }}</span>
            <span class="text-gray-500">（共 {{ copySourceGroup?.websites?.length || 0 }} 筆連結）</span>
          </div>
          <div v-else>
            來源連結：<span class="font-bold text-gray-900">{{ copySourceSite?.name }}</span>
          </div>
        </div>
        <div class="space-y-3">
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">選擇要存入的個人分類</label>
            <select v-model="copyTargetCategory" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white">
              <option value="__CUSTOM__">+ 建立新分類...</option>
              <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </div>
          <div v-if="copyTargetCategory === '__CUSTOM__'">
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">新分類名稱</label>
            <input
              v-model="copyCustomCategory"
              type="text"
              placeholder="輸入新的分類名稱"
              class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>
        </div>
        <div class="flex justify-end gap-2 pt-2 border-t">
          <button @click="closeCopyModal" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold">取消</button>
          <button
            @click="confirmCopySharedWebsites"
            :disabled="copySaving || (copyTargetCategory === '__CUSTOM__' && !copyCustomCategory.trim())"
            class="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ copySaving ? '複製中...' : '確認複製' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';

const props = defineProps({
  siteType: {
    type: String,
    default: 'learning'
  }
});

const apiBase = useRuntimeConfig().public.apiBase;
const route = useRoute();
const router = useRouter();

const basePath = computed(() => (props.siteType === 'cycling' ? '/cycling/cyclingwebsite' : '/notebooks/learningwebsites'));
const personalTabLabel = computed(() => (props.siteType === 'cycling' ? '單車網站' : '個人網站'));
const allSectionTitle = computed(() => (props.siteType === 'cycling' ? '所有單車網站' : '所有學習網站'));
const pageTitle = computed(() => {
  if (selectedCategory.value === 'SHARED') {
    return props.siteType === 'cycling' ? '共享單車網站' : '共享學習網站';
  }
  return props.siteType === 'cycling' ? '單車網站' : '學習網站';
});

const websites = ref([]);
const categories = ref(props.siteType === 'cycling'
  ? ['自行車網站', '自行車 YouTube 頻道', '其它']
  : ['技術文件', '線上課程', '其它']);
const collapsedCategories = ref({});
const selectedCategory = ref('ALL');
const loading = ref(true);
const showAddForm = ref(false);

const newCategoryName = ref('');
const newLinkTitle = ref('');
const newLinkUrl = ref('');
const newLinkCategory = ref(categories.value[0] || '其它');
const saving = ref(false);

const renamingCategory = ref(null);
const renameCategoryInput = ref('');
const renamingSaving = ref(false);

const editingSiteId = ref(null);
const editTitleValue = ref('');
const editUrlValue = ref('');
const editCategoryValue = ref('');

// Sharing state
const myShares = ref([]);
const sharedGroups = ref([]);
const selectedShareOwner = ref('ALL');
const shareCandidates = ref([]);
const shareCandidatesError = ref('');
const shareModalOpen = ref(false);
const shareModalScope = ref('category');
const shareModalCategory = ref(null);
const shareModalWebsiteId = ref(null);
const shareModalLabel = ref('');
const shareTargetUser = ref('');
const sharePermission = ref('read');
const shareSaving = ref(false);

const addingSharedGroupKey = ref(null);
const sharedNewName = ref('');
const sharedNewUrl = ref('');
const editingSharedKey = ref(null);
const sharedEditName = ref('');
const sharedEditUrl = ref('');

// Delete category modal state
const deleteCategoryModalOpen = ref(false);
const deleteCategoryTarget = ref('');
const deleteCategoryMode = ref('move_to_other');
const deletingCategorySaving = ref(false);

// Copy modal state
const copyModalOpen = ref(false);
const copyModalScope = ref('website');
const copySourceGroup = ref(null);
const copySourceSite = ref(null);
const copyTargetCategory = ref('其它');
const copyCustomCategory = ref('');
const copySaving = ref(false);

const sharedWebsitesTotal = computed(() => {
  return sharedGroups.value.reduce((sum, g) => sum + (g.websites?.length || 0), 0);
});

const sharedOwners = computed(() => {
  const counts = {};
  for (const g of sharedGroups.value) {
    const owner = g.owner || '';
    if (!owner) continue;
    counts[owner] = (counts[owner] || 0) + (g.websites ? g.websites.length : 0);
  }
  return Object.entries(counts).map(([owner, count]) => ({ owner, count }));
});

const filteredSharedGroups = computed(() => {
  if (selectedShareOwner.value === 'ALL') return sharedGroups.value;
  return sharedGroups.value.filter(g => g.owner === selectedShareOwner.value);
});

const normalizeCategories = (list) => {
  const seen = new Set();
  const custom = [];
  for (const c of (Array.isArray(list) ? list : [])) {
    const name = String(c || '').trim();
    if (!name || name === '其它' || seen.has(name)) continue;
    seen.add(name);
    custom.push(name);
  }
  return [...custom, '其它'];
};

const getWebsitesByCategory = (category) => {
  return websites.value.filter(w => (w.category || '其它') === category);
};

const visibleCategories = computed(() => {
  if (selectedCategory.value === 'ALL') {
    return categories.value;
  }
  return categories.value.filter(c => c === selectedCategory.value);
});

const deleteCategorySiteCount = computed(() => {
  if (!deleteCategoryTarget.value) return 0;
  return getWebsitesByCategory(deleteCategoryTarget.value).length;
});

const toggleCategory = (category) => {
  collapsedCategories.value[category] = !collapsedCategories.value[category];
};

const syncFromRoute = () => {
  const qView = route.query.view;
  const qCat = route.query.category;
  if (qView === 'shared' || qCat === 'SHARED') {
    selectedCategory.value = 'SHARED';
    showAddForm.value = false;
  } else if (typeof qCat === 'string' && qCat.trim() !== '') {
    selectedCategory.value = qCat;
    newLinkCategory.value = qCat;
    collapsedCategories.value[qCat] = false;
    showAddForm.value = false;
  } else {
    selectedCategory.value = 'ALL';
    newLinkCategory.value = categories.value[0] || '其它';
  }
};

const selectCategory = (cat) => {
  selectedCategory.value = cat;
  if (cat === 'ALL') {
    router.push({ path: basePath.value });
  } else if (cat === 'SHARED') {
    router.push({ path: basePath.value, query: { view: 'shared' } });
  } else {
    router.push({ path: basePath.value, query: { category: cat } });
  }
};

useHead({ title: computed(() => pageTitle.value) });

watch(() => [route.query.category, route.query.view], () => {
  syncFromRoute();
});

const fetchSharingData = async (token) => {
  try {
    const [sharesRes, sharedRes] = await Promise.all([
      fetch(`${apiBase}/users/me/website_shares?site_type=${props.siteType}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      }),
      fetch(`${apiBase}/users/me/shared_websites?site_type=${props.siteType}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
    ]);
    if (sharesRes.ok) {
      const data = await sharesRes.json();
      myShares.value = data.shared_by_me || [];
    }
    if (sharedRes.ok) {
      sharedGroups.value = await sharedRes.json();
      sharedGroups.value.forEach(g => {
        if (collapsedCategories.value[g.group_key] === undefined) {
          collapsedCategories.value[g.group_key] = false;
        }
      });
    }
  } catch (err) {
    console.error('Failed to fetch website sharing data:', err);
  }
};

const fetchWebsitesAndCategories = async () => {
  loading.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const [catRes, webRes] = await Promise.all([
      fetch(`${apiBase}/users/me/learning_website_categories?site_type=${props.siteType}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      }),
      fetch(`${apiBase}/users/me/learning_websites?site_type=${props.siteType}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
    ]);
    if (catRes.ok) {
      categories.value = normalizeCategories(await catRes.json());
      categories.value.forEach(c => {
        if (collapsedCategories.value[c] === undefined) {
          collapsedCategories.value[c] = false;
        }
      });
      if (!categories.value.includes(newLinkCategory.value)) {
        newLinkCategory.value = categories.value[0] || '其它';
      }
    }
    if (webRes.ok) {
      websites.value = await webRes.json();
    }
    await fetchSharingData(token);
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  syncFromRoute();
  fetchWebsitesAndCategories();
});

const saveCategories = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await fetch(`${apiBase}/users/me/learning_website_categories?site_type=${props.siteType}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(categories.value)
    });
  } catch (err) {
    console.error('Failed to save categories', err);
  }
};

const addCategory = async () => {
  const catName = newCategoryName.value.trim();
  if (catName && !categories.value.includes(catName)) {
    categories.value = normalizeCategories([...categories.value, catName]);
    collapsedCategories.value[catName] = false;
    newCategoryName.value = '';
    await saveCategories();
  }
};

const moveCategoryUp = async (index) => {
  if (index > 0 && categories.value[index] !== '其它') {
    const list = [...categories.value];
    const temp = list[index];
    list[index] = list[index - 1];
    list[index - 1] = temp;
    categories.value = list;
    await saveCategories();
  }
};

const moveCategoryDown = async (index) => {
  if (index < categories.value.length - 1 && categories.value[index] !== '其它' && categories.value[index + 1] !== '其它') {
    const list = [...categories.value];
    const temp = list[index];
    list[index] = list[index + 1];
    list[index + 1] = temp;
    categories.value = list;
    await saveCategories();
  }
};

const startRenameCategory = (category) => {
  renamingCategory.value = category;
  renameCategoryInput.value = category;
};

const cancelRenameCategory = () => {
  renamingCategory.value = null;
  renameCategoryInput.value = '';
};

const saveRenameCategory = async (oldName) => {
  const newName = renameCategoryInput.value.trim();
  if (!newName) {
    alert('分類名稱不可為空');
    return;
  }
  if (newName === oldName) {
    cancelRenameCategory();
    return;
  }
  if (categories.value.includes(newName)) {
    alert(`分類「${newName}」已存在`);
    return;
  }

  renamingSaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/learning_website_categories/rename?site_type=${props.siteType}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ old_name: oldName, new_name: newName })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '重新命名失敗');
      return;
    }

    categories.value = normalizeCategories(categories.value.map(c => (c === oldName ? newName : c)));
    websites.value = websites.value.map(w =>
      (w.category || '其它') === oldName ? { ...w, category: newName } : w
    );
    collapsedCategories.value[newName] = collapsedCategories.value[oldName] ?? false;
    if (newLinkCategory.value === oldName) newLinkCategory.value = newName;
    if (editCategoryValue.value === oldName) editCategoryValue.value = newName;
    if (selectedCategory.value === oldName) {
      selectedCategory.value = newName;
      router.replace({ path: basePath.value, query: { category: newName } });
    }
    cancelRenameCategory();
    await fetchSharingData(token);
  } catch (err) {
    console.error(err);
    alert('重新命名時發生錯誤');
  } finally {
    renamingSaving.value = false;
  }
};

const openDeleteCategoryModal = (category) => {
  if (!category || category === '其它') return;
  deleteCategoryTarget.value = category;
  deleteCategoryMode.value = 'move_to_other';
  deleteCategoryModalOpen.value = true;
};

const closeDeleteCategoryModal = () => {
  deleteCategoryModalOpen.value = false;
  deleteCategoryTarget.value = '';
};

const confirmDeleteCategory = async () => {
  const cat = deleteCategoryTarget.value;
  if (!cat || cat === '其它') return;
  deletingCategorySaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const params = new URLSearchParams({
      site_type: props.siteType,
      category: cat,
      mode: deleteCategoryMode.value
    });
    const res = await fetch(`${apiBase}/users/me/learning_website_categories?${params.toString()}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(data.detail || '刪除分類失敗');
      return;
    }

    categories.value = Array.isArray(data.categories)
      ? normalizeCategories(data.categories)
      : categories.value.filter(c => c !== cat);

    if (deleteCategoryMode.value === 'delete_websites') {
      websites.value = websites.value.filter(w => (w.category || '其它') !== cat);
    } else {
      websites.value = websites.value.map(w =>
        (w.category || '其它') === cat ? { ...w, category: '其它' } : w
      );
      collapsedCategories.value['其它'] = false;
    }

    if (newLinkCategory.value === cat) newLinkCategory.value = '其它';
    if (editCategoryValue.value === cat) editCategoryValue.value = '其它';
    if (selectedCategory.value === cat) {
      selectedCategory.value = 'ALL';
      router.replace({ path: basePath.value, query: {} });
    }
    if (renamingCategory.value === cat) cancelRenameCategory();

    closeDeleteCategoryModal();
    await fetchSharingData(token);
  } catch (err) {
    console.error(err);
    alert('刪除分類時發生錯誤');
  } finally {
    deletingCategorySaving.value = false;
  }
};

const addWeblink = async () => {
  if (!newLinkTitle.value || !newLinkUrl.value) return;
  saving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/learning_websites?site_type=${props.siteType}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        name: newLinkTitle.value,
        url: newLinkUrl.value,
        category: newLinkCategory.value || '其它'
      })
    });
    if (res.ok) {
      const created = await res.json();
      websites.value.unshift(created);
      collapsedCategories.value[created.category || '其它'] = false;
      newLinkTitle.value = '';
      newLinkUrl.value = '';
      newLinkCategory.value = selectedCategory.value !== 'ALL' && selectedCategory.value !== 'SHARED'
        ? selectedCategory.value
        : (categories.value[0] || '其它');
      showAddForm.value = false;
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '新增失敗');
    }
  } catch (err) {
    console.error(err);
  } finally {
    saving.value = false;
  }
};

const startEdit = (site) => {
  editingSiteId.value = site.id;
  editTitleValue.value = site.name;
  editUrlValue.value = site.url;
  editCategoryValue.value = site.category || '其它';
};

const cancelEdit = () => {
  editingSiteId.value = null;
  editTitleValue.value = '';
  editUrlValue.value = '';
  editCategoryValue.value = '';
};

const saveEdit = async (site) => {
  const newName = editTitleValue.value.trim();
  const newUrl = editUrlValue.value.trim();
  const newCat = editCategoryValue.value || '其它';
  if (!newName || !newUrl) return;

  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/learning_websites/${site.id}?site_type=${props.siteType}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ name: newName, url: newUrl, category: newCat })
    });
    if (res.ok) {
      const updated = await res.json();
      const idx = websites.value.findIndex(w => w.id === site.id);
      if (idx !== -1) websites.value[idx] = updated;
      collapsedCategories.value[updated.category || '其它'] = false;
      cancelEdit();
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '儲存失敗');
    }
  } catch (err) {
    console.error(err);
  }
};

const deleteSite = async (site) => {
  if (!confirm(`確定要刪除「${site.name}」嗎？`)) return;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/learning_websites/${site.id}?site_type=${props.siteType}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      websites.value = websites.value.filter(w => w.id !== site.id);
    }
  } catch (err) {
    console.error(err);
  }
};

const saveWebsitesOrder = async () => {
  const token = localStorage.getItem('authToken');
  await fetch(`${apiBase}/users/me/learning_websites/reorder?site_type=${props.siteType}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ website_ids: websites.value.map(w => w.id) })
  });
};

const moveSiteInCategory = async (category, siteIndex, direction) => {
  const catSites = getWebsitesByCategory(category);
  const targetIndex = siteIndex + direction;
  if (targetIndex < 0 || targetIndex >= catSites.length) return;

  const siteA = catSites[siteIndex];
  const siteB = catSites[targetIndex];
  const idxA = websites.value.findIndex(w => w.id === siteA.id);
  const idxB = websites.value.findIndex(w => w.id === siteB.id);
  if (idxA === -1 || idxB === -1) return;

  const previous = [...websites.value];
  const updated = [...websites.value];
  updated[idxA] = siteB;
  updated[idxB] = siteA;
  websites.value = updated;

  try {
    await saveWebsitesOrder();
  } catch (err) {
    console.error(err);
    websites.value = previous;
  }
};

// Sharing helpers
const getCategoryShareCount = (category) => {
  return myShares.value.filter(s => s.scope === 'category' && s.category === category).length;
};

const getWebsiteShareCount = (websiteId) => {
  return myShares.value.filter(s => s.scope === 'website' && s.website_id === websiteId).length;
};

const currentModalShares = computed(() => {
  return myShares.value.filter(s => {
    if (s.scope !== shareModalScope.value) return false;
    if (shareModalScope.value === 'category') return s.category === shareModalCategory.value;
    return s.website_id === shareModalWebsiteId.value;
  });
});

const openShareModal = async (scope, category, websiteId, label) => {
  shareModalScope.value = scope;
  shareModalCategory.value = category;
  shareModalWebsiteId.value = websiteId;
  shareModalLabel.value = label;
  shareTargetUser.value = '';
  sharePermission.value = 'read';
  shareCandidatesError.value = '';
  shareModalOpen.value = true;

  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/share_candidates`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      shareCandidates.value = await res.json();
    } else {
      shareCandidatesError.value = '無法載入使用者清單';
    }
  } catch {
    shareCandidatesError.value = '無法載入使用者清單';
  }
};

const closeShareModal = () => {
  shareModalOpen.value = false;
};

const addShare = async () => {
  if (!shareTargetUser.value) return;
  shareSaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/website_shares`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        target_user: shareTargetUser.value,
        site_type: props.siteType,
        scope: shareModalScope.value,
        category: shareModalScope.value === 'category' ? shareModalCategory.value : null,
        website_id: shareModalScope.value === 'website' ? shareModalWebsiteId.value : null,
        permission: sharePermission.value
      })
    });
    if (res.ok) {
      const saved = await res.json();
      const idx = myShares.value.findIndex(s => s.id === saved.id);
      if (idx !== -1) myShares.value[idx] = saved;
      else myShares.value.push(saved);
      shareTargetUser.value = '';
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '分享失敗');
    }
  } catch (err) {
    console.error(err);
  } finally {
    shareSaving.value = false;
  }
};

const updateSharePermission = async (share, permission) => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/website_shares`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        target_user: share.target_user,
        site_type: props.siteType,
        scope: share.scope,
        category: share.category,
        website_id: share.website_id,
        permission
      })
    });
    if (res.ok) {
      const updated = await res.json();
      const idx = myShares.value.findIndex(s => s.id === updated.id);
      if (idx !== -1) myShares.value[idx] = updated;
    }
  } catch (err) {
    console.error(err);
  }
};

const removeShare = async (shareId) => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/website_shares/${shareId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      myShares.value = myShares.value.filter(s => s.id !== shareId);
    }
  } catch (err) {
    console.error(err);
  }
};

// Shared websites interaction
const toggleSharedAddForm = (groupKey) => {
  addingSharedGroupKey.value = addingSharedGroupKey.value === groupKey ? null : groupKey;
  sharedNewName.value = '';
  sharedNewUrl.value = '';
};

const addSharedWebsite = async (group) => {
  if (!sharedNewName.value || !sharedNewUrl.value) return;
  saving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/shared_websites/${encodeURIComponent(group.owner)}/websites?site_type=${props.siteType}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        name: sharedNewName.value,
        url: sharedNewUrl.value,
        category: group.category
      })
    });
    if (res.ok) {
      const created = await res.json();
      group.websites.unshift(created);
      addingSharedGroupKey.value = null;
      sharedNewName.value = '';
      sharedNewUrl.value = '';
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '新增失敗');
    }
  } catch (err) {
    console.error(err);
  } finally {
    saving.value = false;
  }
};

const startSharedEdit = (site) => {
  editingSharedKey.value = `${site.owner}:${site.id}`;
  sharedEditName.value = site.name;
  sharedEditUrl.value = site.url;
};

const cancelSharedEdit = () => {
  editingSharedKey.value = null;
  sharedEditName.value = '';
  sharedEditUrl.value = '';
};

const saveSharedEdit = async (site) => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/shared_websites/${encodeURIComponent(site.owner)}/${site.id}?site_type=${props.siteType}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        name: sharedEditName.value,
        url: sharedEditUrl.value
      })
    });
    if (res.ok) {
      const updated = await res.json();
      site.name = updated.name;
      site.url = updated.url;
      site.domain = updated.domain;
      cancelSharedEdit();
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '儲存失敗');
    }
  } catch (err) {
    console.error(err);
  }
};

// Copy shared websites to personal
const openCopyModal = (scope, group, site = null) => {
  copyModalScope.value = scope;
  copySourceGroup.value = group;
  copySourceSite.value = site;
  const preferredCat = scope === 'category'
    ? (group?.category || '其它')
    : (site?.category || group?.category || '其它');
  if (categories.value.includes(preferredCat)) {
    copyTargetCategory.value = preferredCat;
    copyCustomCategory.value = '';
  } else {
    copyTargetCategory.value = '__CUSTOM__';
    copyCustomCategory.value = preferredCat;
  }
  copyModalOpen.value = true;
};

const closeCopyModal = () => {
  copyModalOpen.value = false;
  copySourceGroup.value = null;
  copySourceSite.value = null;
};

const confirmCopySharedWebsites = async () => {
  if (!copySourceGroup.value) return;
  const destCat = copyTargetCategory.value === '__CUSTOM__'
    ? copyCustomCategory.value.trim()
    : copyTargetCategory.value;
  if (!destCat) return;

  copySaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/shared_websites/copy`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        owner: copySourceGroup.value.owner,
        site_type: props.siteType,
        scope: copyModalScope.value,
        category: copyModalScope.value === 'category' ? copySourceGroup.value.category : null,
        website_id: copyModalScope.value === 'website' ? copySourceSite.value?.id : null,
        target_category: destCat
      })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(data.detail || '複製失敗');
      return;
    }

    if (Array.isArray(data.categories)) {
      categories.value = normalizeCategories(data.categories);
    }
    if (Array.isArray(data.websites)) {
      websites.value = [...data.websites, ...websites.value];
      collapsedCategories.value[data.target_category || destCat] = false;
    }
    closeCopyModal();
    alert(`已成功複製 ${data.copied_count || 0} 筆連結至「${data.target_category || destCat}」！`);
  } catch (err) {
    console.error(err);
    alert('複製連結時發生錯誤');
  } finally {
    copySaving.value = false;
  }
};
</script>
