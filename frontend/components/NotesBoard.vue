<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen">
    <navbar />
    
    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0">
      <!-- 個人筆記 / 共享筆記 書籤頁籤（主框正上方左側） -->
      <div class="min-h-9 flex items-end gap-1 pl-2">
        <button
          @click="selectCategory('ALL')"
          :class="selectedCategory !== 'SHARED' ? 'bg-white text-blue-600 shadow-sm relative z-10 pb-2.5 -mb-px' : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-gray-800'"
          class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
        >
          個人筆記
        </button>
        <button
          @click="selectCategory('SHARED')"
          :class="selectedCategory === 'SHARED' ? 'bg-white text-indigo-600 shadow-sm relative z-10 pb-2.5 -mb-px' : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-indigo-700'"
          class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
        >
          共享筆記 ({{ sharedNotesTotal }})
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

        <!-- Shared Mode Filter Bar (Only Sharers, No Personal Categories / Add Category) -->
        <div v-if="selectedCategory === 'SHARED'" class="flex flex-wrap items-center gap-2 mb-6 pb-4 border-b border-gray-200">
          <button
            @click="selectedShareOwner = 'ALL'"
            :class="selectedShareOwner === 'ALL' ? 'bg-indigo-600 text-white' : 'bg-indigo-100 text-indigo-700 hover:bg-indigo-200'"
            class="px-3 py-1.5 rounded-full text-sm font-semibold transition"
          >
            全部分享者 ({{ sharedNotesTotal }})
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

        <!-- Category Quick Filter Tabs + Add Category (Personal Mode) -->
        <div v-else class="flex flex-wrap justify-between items-center gap-3 mb-6 pb-4 border-b border-gray-200">
          <div class="flex flex-wrap gap-2">
            <button
              @click="selectCategory('ALL')"
              :class="selectedCategory === 'ALL' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              全部<span v-if="!loading"> ({{ notes.length }})</span>
            </button>
            <button
              v-for="cat in categories"
              :key="cat"
              @click="selectCategory(cat)"
              :class="selectedCategory === cat ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              {{ cat }}<span v-if="!loading"> ({{ getNotesByCategory(cat).length }})</span>
            </button>
          </div>
          <div class="flex gap-2 items-center">
            <input v-model="newCategoryName" type="text" placeholder="新分類名稱" class="border rounded px-2 py-1 text-sm">
            <button @click="addCategory" class="bg-green-500 hover:bg-green-600 text-white px-3 py-1 rounded text-sm font-bold">加入分類</button>
          </div>
        </div>
        
        <!-- Notes List -->
        <div>
          <div class="flex flex-wrap justify-between items-center gap-3 mb-4">
            <h2 class="text-xl font-bold">
              {{ selectedCategory === 'SHARED' ? '與我共用的筆記' : (selectedCategory === 'ALL' ? '筆記分類' : `${selectedCategory} 筆記`) }}
            </h2>
            <div v-if="selectedCategory !== 'SHARED'" class="flex flex-wrap items-center gap-2">
              <button
                @click="openImportModal"
                class="bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-1.5 px-3 rounded text-sm transition inline-flex items-center gap-1"
                title="匯入 JSON 筆記"
              >
                <span>匯入 JSON</span>
              </button>
              <button
                @click="exportNotesJson('all')"
                :disabled="notes.length === 0"
                class="bg-slate-600 hover:bg-slate-700 disabled:opacity-40 text-white font-bold py-1.5 px-3 rounded text-sm transition inline-flex items-center gap-1"
                title="匯出目前筆記本全部筆記為 JSON"
              >
                <span>匯出全部 JSON</span>
              </button>
              <button
                @click="showAddForm = !showAddForm"
                class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-1.5 px-4 rounded text-sm transition inline-flex items-center gap-1"
              >
                <span>{{ showAddForm ? '收合新增筆記' : '+ 新增筆記' }}</span>
              </button>
            </div>
          </div>

          <!-- Add New Note Form (Collapsible) -->
          <div v-show="showAddForm" class="mb-6 border border-gray-300 p-6 rounded-lg bg-gray-50">
            <h3 class="text-lg font-bold mb-4">Add New Note</h3>
            <form @submit.prevent="addNote" class="space-y-4">
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">Title</label>
                <input v-model="newNoteTitle" type="text" placeholder="Note title" required
                       class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline">
              </div>
              
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">Category</label>
                <select v-model="newNoteCategory" class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline">
                  <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
                </select>
              </div>
              
              <div>
                <label class="block text-gray-700 text-sm font-bold mb-2">Content (Markdown supported)</label>
                <textarea v-model="newNoteBody" rows="5" placeholder="Write your notes here..."
                       class="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"></textarea>
              </div>

              <div class="flex items-center gap-4">
                <label class="cursor-pointer bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-2 px-4 rounded inline-flex items-center">
                  <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"></path></svg>
                  <span>Upload Image</span>
                  <input type="file" class="hidden" accept=".jpg,.jpeg,.png" @change="(e) => uploadImage(e, 'new')">
                </label>
                <span v-if="uploadingImg" class="text-sm text-gray-600">Uploading...</span>
              </div>
              
              <button type="submit" :disabled="saving"
                      class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded focus:outline-none focus:shadow-outline disabled:opacity-50">
                {{ saving ? 'Saving...' : 'Add Note' }}
              </button>
            </form>
          </div>
          <div v-if="loading" class="text-gray-500 py-4">載入中...</div>

          <!-- Shared Notes View -->
          <div v-else-if="selectedCategory === 'SHARED'" class="space-y-6">
            <div v-if="filteredSharedGroups.length === 0" class="text-gray-600">目前沒有其他人分享筆記給您。</div>
            <div v-for="group in filteredSharedGroups" :key="group.group_key" class="border border-indigo-200 rounded-lg overflow-hidden bg-white">
              <div
                @click="toggleCategory(group.group_key)"
                class="bg-indigo-50 px-4 py-3 flex flex-wrap justify-between items-center gap-2 cursor-pointer hover:bg-indigo-100 transition"
              >
                <div class="flex items-center gap-2">
                  <span class="px-2 py-0.5 text-xs font-bold rounded bg-indigo-600 text-white">來自 {{ group.owner }}</span>
                  <span class="px-2 py-0.5 text-xs font-semibold rounded bg-gray-200 text-gray-700">
                    {{ group.note_type === 'travel' ? '旅遊筆記' : '學習筆記' }}
                  </span>
                  <h3 class="text-lg font-bold text-gray-800">{{ group.title }} ({{ group.notes.length }})</h3>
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
                    v-if="group.scope === 'category' && group.notes.length > 0"
                    @click="openCopyModal('category', group)"
                    class="bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 font-semibold py-1 px-2.5 rounded text-xs transition"
                    title="複製此分類所有筆記到我的筆記"
                  >
                    複製分類到我的筆記
                  </button>
                  <button
                    v-if="group.notes.length > 0"
                    @click="exportSharedGroupPdf(group)"
                    class="bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 font-semibold py-1 px-2.5 rounded text-xs transition"
                    title="匯出此分享分類為 PDF"
                  >
                    匯出 PDF
                  </button>
                  <button
                    v-if="group.scope === 'category' && group.permission === 'edit'"
                    @click="toggleSharedAddForm(group.group_key)"
                    class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-1 px-3 rounded text-xs transition"
                  >
                    {{ addingSharedGroupKey === group.group_key ? '收合' : '+ 新增筆記' }}
                  </button>
                  <svg @click="toggleCategory(group.group_key)" :class="{'rotate-180': !collapsedCategories[group.group_key]}" class="w-5 h-5 transform transition-transform cursor-pointer" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                  </svg>
                </div>
              </div>

              <!-- Shared Category Add Form -->
              <div v-if="addingSharedGroupKey === group.group_key" class="p-6 bg-gray-50 border-b border-gray-200">
                <h4 class="text-md font-bold mb-3">新增筆記至 {{ group.owner }} / {{ group.category }}</h4>
                <form @submit.prevent="addSharedNote(group)" class="space-y-3">
                  <input v-model="sharedNewTitle" type="text" placeholder="Note title" required class="border rounded w-full py-2 px-3 text-gray-700" />
                  <textarea v-model="sharedNewBody" rows="4" placeholder="Write your notes here..." class="border rounded w-full py-2 px-3 text-gray-700"></textarea>
                  <div class="flex gap-2 justify-end">
                    <button type="button" @click="addingSharedGroupKey = null" class="px-3 py-1.5 border rounded text-gray-600 hover:bg-gray-100 text-sm">取消</button>
                    <button type="submit" :disabled="saving" class="px-4 py-1.5 bg-blue-500 hover:bg-blue-700 text-white rounded text-sm font-bold disabled:opacity-50">
                      {{ saving ? '儲存中...' : '新增' }}
                    </button>
                  </div>
                </form>
              </div>

              <div v-show="!collapsedCategories[group.group_key]" class="divide-y divide-gray-200">
                <div v-if="group.notes.length === 0" class="p-6 text-gray-500 text-center text-sm italic">
                  此分享分類目前尚無筆記。
                </div>
                <div v-for="note in group.notes" :key="`${note.owner}:${note.id}`" class="p-6 hover:bg-gray-50 transition">
                  <!-- Shared Note Edit Mode -->
                  <div v-if="editingSharedKey === `${note.owner}:${note.id}`" class="space-y-4">
                    <input v-model="sharedEditTitle" type="text" class="border rounded px-3 py-2 w-full font-bold text-lg" />
                    <textarea v-model="sharedEditBody" rows="8" class="border rounded px-3 py-2 w-full"></textarea>
                    <div class="flex items-center gap-4">
                      <label class="cursor-pointer bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-1 px-3 rounded inline-flex items-center text-sm">
                        <span>Insert Image</span>
                        <input type="file" class="hidden" accept=".jpg,.jpeg,.png" @change="(e) => uploadImage(e, 'shared_edit')">
                      </label>
                      <span v-if="uploadingImg" class="text-sm text-gray-600">Uploading...</span>
                    </div>
                    <div class="flex gap-2 justify-end">
                      <button @click="cancelSharedEdit" class="px-4 py-2 border rounded text-gray-600 hover:bg-gray-100">Cancel</button>
                      <button @click="saveSharedEdit(note)" class="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600">Save</button>
                    </div>
                  </div>
                  <!-- Shared Note View Mode -->
                  <div v-else>
                    <div class="flex justify-between items-center cursor-pointer" @click="toggleNote(`${note.owner}:${note.id}`)">
                      <div class="flex items-center gap-2">
                        <svg :class="{'rotate-90': expandedNotes.includes(`${note.owner}:${note.id}`)}" class="w-5 h-5 text-gray-500 transform transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                        </svg>
                        <h3 class="text-xl font-bold text-gray-800">{{ note.title }}</h3>
                        <span
                          v-if="group.scope === 'note'"
                          :class="note.permission === 'edit' ? 'bg-green-100 text-green-800' : 'bg-gray-200 text-gray-700'"
                          class="px-2 py-0.5 text-xs font-semibold rounded"
                        >
                          {{ note.permission === 'edit' ? '可編輯' : '只讀' }}
                        </span>
                      </div>
                      <div class="flex items-center gap-2" @click.stop>
                        <button
                          @click="openCopyModal('note', group, note)"
                          class="text-xs font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 px-2 py-0.5 rounded transition"
                          title="複製此筆記到我的筆記"
                        >
                          複製到我的筆記
                        </button>
                        <button @click="exportNotePdf(note)" class="text-xs font-semibold text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200 px-2 py-0.5 rounded transition" title="匯出此筆記為 PDF">
                          PDF
                        </button>
                        <button v-if="note.permission === 'edit'" @click="startSharedEdit(note)" class="text-gray-400 hover:text-blue-600" title="Edit">
                          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                          </svg>
                        </button>
                      </div>
                    </div>
                    <div v-show="expandedNotes.includes(`${note.owner}:${note.id}`)" class="mt-4 pt-4 border-t border-gray-100">
                      <div class="prose max-w-none text-gray-700 markdown-body" v-html="renderMarkdown(note.body)"></div>
                      <div class="mt-6 text-xs text-gray-400">
                        最後更新：{{ new Date(note.updated_at).toLocaleString() }}
                        <span v-if="note.last_edited_by"> · Last edited by {{ note.last_edited_by }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div v-else-if="notes.length === 0 && selectedCategory === 'ALL'" class="text-gray-600">尚無筆記，開始新增第一篇吧！</div>
          
          <div v-else class="space-y-6">
            <div v-for="(category, index) in visibleCategories" :key="category" class="border border-gray-300 rounded-lg overflow-hidden bg-white">
              <!-- Category Header -->
              <div 
                @click="toggleCategory(category)"
                class="bg-gray-200 px-4 py-3 flex justify-between items-center cursor-pointer hover:bg-gray-300 transition"
              >
                <div class="flex items-center gap-3">
                  <div v-if="selectedCategory === 'ALL' && category !== '其它'" class="flex flex-col items-center" @click.stop>
                    <button @click="moveCategoryUp(index)" :disabled="index === 0" class="text-gray-500 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-500 -mb-1" title="上移">
                      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" clip-rule="evenodd" />
                      </svg>
                    </button>
                    <button @click="moveCategoryDown(index)" :disabled="index >= categories.length - 1 || categories[index + 1] === '其它'" class="text-gray-500 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-500 -mt-1" title="下移">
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
                    <h3 class="text-lg font-bold text-gray-800">{{ category }} ({{ getNotesByCategory(category).length }})</h3>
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
                      v-if="showTransferButtons"
                      @click.stop="openCategoryTransferModal(category)"
                      class="text-xs font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 px-2 py-0.5 rounded transition"
                      title="轉移分類"
                    >
                      轉移
                    </button>
                    <button
                      v-if="getNotesByCategory(category).length > 1"
                      @click.stop="openSortModal(category)"
                      class="text-xs font-semibold text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200 px-2 py-0.5 rounded transition"
                      title="批次調整此分類內筆記順序"
                    >
                      排序
                    </button>
                    <button
                      v-if="getNotesByCategory(category).length > 0"
                      @click.stop="exportNotesJson('category', category)"
                      class="text-xs font-semibold text-slate-700 bg-white hover:bg-slate-100 border border-slate-300 px-2 py-0.5 rounded transition"
                      title="匯出此分類為 JSON"
                    >
                      JSON
                    </button>
                    <button
                      v-if="getNotesByCategory(category).length > 0"
                      @click.stop="exportCategoryPdf(category)"
                      class="text-xs font-semibold text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200 px-2 py-0.5 rounded transition"
                      title="匯出此分類為 PDF"
                    >
                      PDF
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
                <svg :class="{'rotate-180': !collapsedCategories[category]}" class="w-5 h-5 transform transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                </svg>
              </div>
              
              <!-- Category Content -->
              <div v-show="!collapsedCategories[category]" class="divide-y divide-gray-200">
                <div v-if="getNotesByCategory(category).length === 0" class="p-6 text-gray-500 text-center text-sm italic">
                  此分類尚無筆記。
                </div>
                
                <div v-for="(note, noteIndex) in getNotesByCategory(category)" :key="note.id" class="p-6 hover:bg-gray-50 transition">
                  <!-- Editing Mode -->
                  <div v-if="editingNoteId === note.id" class="space-y-4">
                    <div class="flex gap-2">
                      <input v-model="editTitle" type="text" class="border rounded px-3 py-2 flex-1 font-bold text-lg" />
                      <select v-model="editCategory" class="border rounded px-3 py-2 w-48 bg-white">
                        <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
                      </select>
                    </div>
                    <textarea v-model="editBody" rows="8" class="border rounded px-3 py-2 w-full"></textarea>
                    
                    <div class="flex items-center gap-4">
                      <label class="cursor-pointer bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-1 px-3 rounded inline-flex items-center text-sm">
                        <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"></path></svg>
                        <span>Insert Image</span>
                        <input type="file" class="hidden" accept=".jpg,.jpeg,.png" @change="(e) => uploadImage(e, 'edit')">
                      </label>
                      <span v-if="uploadingImg" class="text-sm text-gray-600">Uploading...</span>
                    </div>

                    <div class="flex gap-2 justify-end">
                      <button @click="cancelEdit" class="px-4 py-2 border rounded text-gray-600 hover:bg-gray-100">Cancel</button>
                      <button @click="saveEdit(note)" class="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600">Save</button>
                    </div>
                  </div>

                  <!-- View Mode -->
                  <div v-else>
                    <div class="flex justify-between items-center cursor-pointer" @click="toggleNote(note.id)">
                      <div class="flex items-center gap-2">
                        <div class="flex flex-col items-center" @click.stop>
                          <button
                            @click="moveNoteInCategory(category, noteIndex, -1)"
                            :disabled="noteIndex === 0"
                            class="text-gray-400 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-400 -mb-1"
                            title="上移"
                          >
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                              <path fill-rule="evenodd" d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" clip-rule="evenodd" />
                            </svg>
                          </button>
                          <button
                            @click="moveNoteInCategory(category, noteIndex, 1)"
                            :disabled="noteIndex >= getNotesByCategory(category).length - 1"
                            class="text-gray-400 hover:text-blue-600 disabled:opacity-30 disabled:hover:text-gray-400 -mt-1"
                            title="下移"
                          >
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                              <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                            </svg>
                          </button>
                        </div>
                        <svg :class="{'rotate-90': expandedNotes.includes(note.id)}" class="w-5 h-5 text-gray-500 transform transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                        </svg>
                        <h3 class="text-xl font-bold text-gray-800">{{ note.title }}</h3>
                      </div>
                      <div class="flex gap-2 items-center" @click.stop>
                        <span v-if="getNoteShareCount(note.id) > 0" class="text-xs font-semibold text-indigo-700 bg-indigo-100 px-2 py-0.5 rounded">
                          已分享 ({{ getNoteShareCount(note.id) }})
                        </span>
                        <button v-if="showTransferButtons" @click="openTransferModal(note)" class="text-xs font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 px-2 py-0.5 rounded transition" title="轉移筆記">
                          轉移
                        </button>
                        <button @click="exportNotesJson('note', null, note)" class="text-xs font-semibold text-slate-700 bg-slate-50 hover:bg-slate-100 border border-slate-300 px-2 py-0.5 rounded transition" title="匯出此筆記為 JSON">
                          JSON
                        </button>
                        <button @click="exportNotePdf(note)" class="text-xs font-semibold text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200 px-2 py-0.5 rounded transition" title="匯出此筆記為 PDF">
                          PDF
                        </button>
                        <button @click="openShareModal('note', null, note.id, note.title)" class="text-gray-400 hover:text-indigo-600" title="分享此筆記">
                          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
                          </svg>
                        </button>
                        <button @click="startEdit(note)" class="text-gray-400 hover:text-blue-600" title="Edit">
                          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                          </svg>
                        </button>
                        <button @click="deleteNote(note.id)" class="text-gray-400 hover:text-red-600" title="Delete">
                          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                        </button>
                      </div>
                    </div>
                    
                    <div v-show="expandedNotes.includes(note.id)" class="mt-4 pt-4 border-t border-gray-100">
                      <div class="prose max-w-none text-gray-700 markdown-body" v-html="renderMarkdown(note.body)"></div>
                      <div class="mt-6 text-xs text-gray-400">
                        最後更新：{{ new Date(note.updated_at).toLocaleString() }}
                        <span v-if="note.last_edited_by"> · Last edited by {{ note.last_edited_by }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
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
            分享{{ shareModalScope === 'category' ? '分類' : '筆記' }}：{{ shareModalLabel }}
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

    <!-- 轉移筆記 / 分類 Modal -->
    <div v-if="showTransferModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl max-w-sm w-full p-6 space-y-4">
        <div class="flex justify-between items-center border-b pb-3">
          <h3 class="text-lg font-bold text-gray-800">{{ transferScope === 'category' ? '轉移分類' : '轉移筆記' }}</h3>
          <button @click="showTransferModal = false" class="text-gray-400 hover:text-gray-600 font-bold text-xl">×</button>
        </div>
        <div v-if="transferScope === 'category'" class="text-sm text-gray-700">
          分類：<span class="font-bold text-gray-900">{{ transferCategoryTarget }}</span>
          <span class="text-gray-500">（共 {{ getNotesByCategory(transferCategoryTarget).length }} 篇筆記）</span>
        </div>
        <div v-else class="text-sm text-gray-700">
          筆記：<span class="font-bold text-gray-900">{{ transferNoteTarget?.title }}</span>
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">選擇目標筆記本</label>
          <select
            v-model="transferTargetType"
            @change="onTransferTargetTypeChange"
            class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:border-teal-500"
          >
            <option v-for="nb in targetNotebookOptions" :key="nb.value" :value="nb.value">
              {{ nb.label }}
            </option>
          </select>
        </div>
        <div v-if="transferScope === 'note'">
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">選擇目標分類</label>
          <select v-model="transferTargetCategory" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:border-teal-500">
            <option v-for="cat in transferCategoryOptions" :key="cat" :value="cat">
              {{ cat }}
            </option>
          </select>
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button @click="showTransferModal = false" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold">取消</button>
          <button
            @click="confirmTransfer"
            :disabled="transferSaving || !transferTargetType"
            class="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ transferSaving ? '轉移中...' : '確認轉移' }}
          </button>
        </div>
      </div>
    </div>
    <!-- 匯入 JSON Modal -->
    <div v-if="importModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeImportModal">
      <div class="bg-white rounded-xl shadow-2xl max-w-2xl w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center border-b pb-3">
          <h3 class="text-lg font-bold text-gray-900">匯入筆記（JSON）</h3>
          <button @click="closeImportModal" class="text-gray-400 hover:text-gray-600 font-bold text-xl">&times;</button>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-2 bg-gray-50 border rounded-lg p-3">
          <label class="cursor-pointer bg-white hover:bg-gray-100 border border-gray-300 text-gray-800 font-semibold py-1.5 px-3 rounded text-sm inline-flex items-center gap-2">
            <span>選擇 .json 檔案</span>
            <input type="file" class="hidden" accept=".json,application/json" @change="handleImportFileUpload" />
          </label>
          <span v-if="importFileName" class="text-xs text-gray-600 truncate max-w-xs">已載入：{{ importFileName }}</span>
          <button
            type="button"
            @click="showImportFormatHelp = !showImportFormatHelp"
            class="text-xs font-semibold text-blue-600 hover:text-blue-800 underline"
          >
            {{ showImportFormatHelp ? '隱藏格式範例' : '查看 / 複製格式範例' }}
          </button>
        </div>

        <div v-if="showImportFormatHelp" class="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs space-y-2">
          <div class="flex justify-between items-center">
            <span class="font-bold text-slate-700">支援 3 種 JSON 格式（僅 title 必填，body / category 選填）：</span>
            <button
              type="button"
              @click="copyImportExample"
              class="px-2 py-1 bg-slate-700 hover:bg-slate-800 text-white rounded text-xs font-semibold"
            >
              {{ importExampleCopied ? '已複製！' : '複製精簡範例' }}
            </button>
          </div>
          <pre class="bg-white border rounded p-2 overflow-x-auto text-slate-700 leading-relaxed">{{ IMPORT_FORMAT_EXAMPLE }}</pre>
          <p class="text-slate-500">亦可直接貼上「匯出 JSON」產生的檔案內容，或單篇物件 <code>{"title": "...", "body": "..."}</code>。匯入會一律建立為新筆記，並自動新增不存在的分類。</p>
        </div>

        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1">JSON 內容（可直接貼上或編輯）</label>
          <textarea
            v-model="importRawText"
            rows="8"
            placeholder='貼上 JSON，例如：[{"title": "筆記標題", "body": "## 內容", "category": "工作"}]'
            class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-emerald-500"
          ></textarea>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 bg-gray-50 p-3 rounded-lg border">
          <div>
            <label class="block text-xs font-bold text-gray-700 mb-1.5">分類處理方式</label>
            <div class="space-y-1.5 text-sm">
              <label class="flex items-center gap-2 cursor-pointer">
                <input type="radio" v-model="importCategoryMode" value="from_json" />
                <span>依 JSON 內的 category（無則使用預設分類）</span>
              </label>
              <label class="flex items-center gap-2 cursor-pointer">
                <input type="radio" v-model="importCategoryMode" value="override" />
                <span>全部強制匯入至指定分類</span>
              </label>
            </div>
          </div>
          <div>
            <label class="block text-xs font-bold text-gray-700 mb-1.5">
              {{ importCategoryMode === 'override' ? '指定目標分類' : '預設分類（當 JSON 未指定時）' }}
            </label>
            <select v-model="importTargetCategory" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white">
              <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </div>
        </div>

        <!-- Preview / Validation -->
        <div v-if="importRawText.trim()" class="rounded-lg border p-3 text-sm" :class="parsedImportPreview.error ? 'bg-red-50 border-red-200 text-red-700' : 'bg-emerald-50 border-emerald-200 text-emerald-800'">
          <div v-if="parsedImportPreview.error" class="font-semibold">
            格式錯誤：{{ parsedImportPreview.error }}
          </div>
          <div v-else class="space-y-1">
            <div class="font-bold">解析成功：共 {{ parsedImportPreview.items.length }} 篇筆記準備匯入</div>
            <ul class="list-disc pl-5 text-xs space-y-0.5 max-h-28 overflow-y-auto">
              <li v-for="(item, idx) in parsedImportPreview.items.slice(0, 8)" :key="idx">
                <span class="font-semibold">{{ item.title }}</span>
                <span class="text-emerald-700"> — 分類：{{ importCategoryMode === 'override' ? importTargetCategory : (item.category || importTargetCategory) }}</span>
              </li>
              <li v-if="parsedImportPreview.items.length > 8" class="italic">...還有 {{ parsedImportPreview.items.length - 8 }} 篇</li>
            </ul>
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-2 border-t">
          <button @click="closeImportModal" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold">取消</button>
          <button
            @click="confirmImportNotes"
            :disabled="importingSaving || !parsedImportPreview.items.length || Boolean(parsedImportPreview.error)"
            class="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ importingSaving ? '匯入中...' : `確認匯入 (${parsedImportPreview.items.length})` }}
          </button>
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
            <span class="text-gray-500">（共 {{ deleteCategoryNoteCount }} 篇筆記）</span>
          </p>
          <p v-if="deleteCategoryNoteCount === 0" class="text-gray-600">
            此分類目前沒有筆記，確定要刪除嗎？
          </p>
          <div v-else class="bg-gray-50 border rounded-lg p-3 space-y-2">
            <p class="font-semibold text-gray-800 text-xs">請選擇此分類下筆記的處理方式：</p>
            <label class="flex items-start gap-2 cursor-pointer">
              <input type="radio" v-model="deleteCategoryMode" value="move_to_other" class="mt-0.5" />
              <span>將這 {{ deleteCategoryNoteCount }} 篇筆記移至「其它」分類（保留筆記）</span>
            </label>
            <label class="flex items-start gap-2 cursor-pointer text-red-700">
              <input type="radio" v-model="deleteCategoryMode" value="delete_notes" class="mt-0.5" />
              <span>連同這 {{ deleteCategoryNoteCount }} 篇筆記一併永久刪除</span>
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

    <!-- 批次排序 Modal -->
    <div v-if="sortModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeSortModal">
      <div class="bg-white rounded-xl shadow-2xl max-w-2xl w-full p-6 space-y-4 max-h-[90vh] flex flex-col">
        <div class="flex justify-between items-center border-b pb-3">
          <div>
            <h3 class="text-lg font-bold text-gray-900">調整筆記順序：{{ sortTargetCategory }}</h3>
            <p class="text-xs text-gray-500 mt-0.5">共 {{ sortDraftNotes.length }} 篇筆記 · 可直接拖曳列項目，或使用右側快捷按鈕</p>
          </div>
          <button @click="closeSortModal" class="text-gray-400 hover:text-gray-600 font-bold text-xl">&times;</button>
        </div>

        <!-- 一鍵排序工具列 -->
        <div class="flex flex-wrap items-center gap-2 bg-gray-50 border rounded-lg p-2.5 text-xs">
          <span class="font-semibold text-gray-600 mr-1">一鍵排序：</span>
          <button type="button" @click="quickSortDraft('title_asc')" class="px-2.5 py-1 bg-white hover:bg-gray-100 border border-gray-300 rounded font-semibold text-gray-700">
            標題 A→Z
          </button>
          <button type="button" @click="quickSortDraft('title_desc')" class="px-2.5 py-1 bg-white hover:bg-gray-100 border border-gray-300 rounded font-semibold text-gray-700">
            標題 Z→A
          </button>
          <button type="button" @click="quickSortDraft('updated_desc')" class="px-2.5 py-1 bg-white hover:bg-gray-100 border border-gray-300 rounded font-semibold text-gray-700">
            最新更新
          </button>
          <button type="button" @click="quickSortDraft('updated_asc')" class="px-2.5 py-1 bg-white hover:bg-gray-100 border border-gray-300 rounded font-semibold text-gray-700">
            最舊更新
          </button>
          <button type="button" @click="quickSortDraft('reverse')" class="px-2.5 py-1 bg-white hover:bg-gray-100 border border-gray-300 rounded font-semibold text-gray-700">
            反轉順序
          </button>
        </div>

        <!-- 純標題拖曳列表 -->
        <div class="flex-1 overflow-y-auto border rounded-lg divide-y divide-gray-200 max-h-[55vh]">
          <div
            v-for="(note, idx) in sortDraftNotes"
            :key="note.id"
            draggable="true"
            @dragstart="onSortDragStart(idx)"
            @dragover.prevent="onSortDragOver(idx)"
            @dragenter.prevent="onSortDragOver(idx)"
            @drop.prevent="onSortDrop(idx)"
            @dragend="onSortDragEnd"
            :class="[
              'flex items-center justify-between gap-3 px-3 py-2.5 bg-white hover:bg-gray-50 transition cursor-grab active:cursor-grabbing select-none',
              sortDragOverIndex === idx && sortDragIndex !== idx ? 'border-t-2 border-t-blue-500 bg-blue-50' : '',
              sortDragIndex === idx ? 'opacity-50 bg-gray-100' : ''
            ]"
          >
            <div class="flex items-center gap-2.5 min-w-0 flex-1">
              <span class="text-gray-400 font-bold text-sm leading-none" title="拖曳調整順序">⋮⋮</span>
              <span class="w-6 h-6 rounded-full bg-gray-100 text-gray-600 text-xs font-bold flex items-center justify-center shrink-0">
                {{ idx + 1 }}
              </span>
              <span class="font-semibold text-gray-800 text-sm truncate">{{ note.title }}</span>
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <button
                type="button"
                @click="moveSortDraftItem(idx, 0)"
                :disabled="idx === 0"
                class="px-1.5 py-0.5 text-xs border rounded bg-white hover:bg-gray-100 text-gray-600 disabled:opacity-30"
                title="移到最頂端"
              >
                置頂
              </button>
              <button
                type="button"
                @click="moveSortDraftItem(idx, idx - 1)"
                :disabled="idx === 0"
                class="px-1.5 py-0.5 text-xs border rounded bg-white hover:bg-gray-100 text-gray-600 disabled:opacity-30"
                title="上移一格"
              >
                ▲
              </button>
              <button
                type="button"
                @click="moveSortDraftItem(idx, idx + 1)"
                :disabled="idx === sortDraftNotes.length - 1"
                class="px-1.5 py-0.5 text-xs border rounded bg-white hover:bg-gray-100 text-gray-600 disabled:opacity-30"
                title="下移一格"
              >
                ▼
              </button>
              <button
                type="button"
                @click="moveSortDraftItem(idx, sortDraftNotes.length - 1)"
                :disabled="idx === sortDraftNotes.length - 1"
                class="px-1.5 py-0.5 text-xs border rounded bg-white hover:bg-gray-100 text-gray-600 disabled:opacity-30"
                title="移到最底端"
              >
                置底
              </button>
            </div>
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-2 border-t">
          <button @click="closeSortModal" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold">取消</button>
          <button
            @click="confirmSortOrder"
            :disabled="sortSaving"
            class="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ sortSaving ? '儲存中...' : '儲存排序' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 複製分享筆記到我的筆記 Modal -->
    <div v-if="copyModalOpen" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeCopyModal">
      <div class="bg-white rounded-xl shadow-2xl max-w-md w-full p-6 space-y-4">
        <div class="flex justify-between items-center border-b pb-3">
          <h3 class="text-lg font-bold text-gray-900">
            {{ copyModalScope === 'category' ? '複製分享分類到我的筆記' : '複製分享筆記到我的筆記' }}
          </h3>
          <button @click="closeCopyModal" class="text-gray-400 hover:text-gray-600 font-bold text-xl">&times;</button>
        </div>

        <div class="text-sm text-gray-700 space-y-1 bg-indigo-50 border border-indigo-100 rounded-lg p-3">
          <div>分享者：<span class="font-bold text-indigo-800">{{ copySourceGroup?.owner }}</span></div>
          <div v-if="copyModalScope === 'category'">
            來源分類：<span class="font-bold text-gray-900">{{ copySourceGroup?.category }}</span>
            <span class="text-gray-500">（共 {{ copySourceGroup?.notes?.length || 0 }} 篇筆記）</span>
          </div>
          <div v-else>
            來源筆記：<span class="font-bold text-gray-900">{{ copySourceNote?.title }}</span>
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
            @click="confirmCopySharedNotes"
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
import { marked } from 'marked';

const props = defineProps({
  noteType: {
    type: String,
    default: 'learning'
  }
});

const apiBase = useRuntimeConfig().public.apiBase;
const route = useRoute();
const router = useRouter();

const NOTEBOOK_TYPES = [
  { value: 'learning', label: '學習筆記' },
  { value: 'travel', label: '旅遊筆記' }
];
const basePath = computed(() => (props.noteType === 'travel' ? '/cycling/notetravel' : '/notebooks/notelearning'));
const targetNotebookOptions = computed(() => NOTEBOOK_TYPES.filter(nb => nb.value !== props.noteType));
const pageTitle = computed(() => {
  if (selectedCategory.value === 'SHARED') {
    return props.noteType === 'travel' ? '共用旅遊筆記' : '共用學習筆記';
  }
  return props.noteType === 'travel' ? '旅遊筆記' : '學習筆記';
});

const notes = ref([]);
const categories = ref([]);
const loading = ref(true);

const selectedCategory = ref('ALL');
const showAddForm = ref(false);

const newNoteTitle = ref('');
const newNoteBody = ref('');
const newNoteCategory = ref('其它');
const saving = ref(false);
const uploadingImg = ref(false);

const newCategoryName = ref('');
const collapsedCategories = ref({});

const editingNoteId = ref(null);
const editTitle = ref('');
const editBody = ref('');
const editCategory = ref('');

const expandedNotes = ref([]);
const renamingCategory = ref(null);
const renameCategoryInput = ref('');
const renamingSaving = ref(false);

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
    const response = await fetch(`${apiBase}/users/me/note_categories/rename?note_type=${props.noteType}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ old_name: oldName, new_name: newName })
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      alert(err.detail || '重新命名失敗');
      return;
    }

    categories.value = categories.value.map(c => (c === oldName ? newName : c));
    notes.value = notes.value.map(n =>
      (n.category || '其它') === oldName ? { ...n, category: newName } : n
    );
    collapsedCategories.value[newName] = collapsedCategories.value[oldName] ?? false;

    if (newNoteCategory.value === oldName) {
      newNoteCategory.value = newName;
    }
    if (editCategory.value === oldName) {
      editCategory.value = newName;
    }
    if (selectedCategory.value === oldName) {
      selectedCategory.value = newName;
      router.replace({ path: basePath.value, query: { category: newName } });
    }
    cancelRenameCategory();
  } catch (err) {
    console.error(err);
    alert('重新命名時發生錯誤');
  } finally {
    renamingSaving.value = false;
  }
};

// --- Delete Category ---
const deleteCategoryModalOpen = ref(false);
const deleteCategoryTarget = ref('');
const deleteCategoryMode = ref('move_to_other');
const deletingCategorySaving = ref(false);
const deleteCategoryNoteCount = computed(() => {
  if (!deleteCategoryTarget.value) return 0;
  return getNotesByCategory(deleteCategoryTarget.value).length;
});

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
      note_type: props.noteType,
      category: cat,
      mode: deleteCategoryMode.value
    });
    const response = await fetch(`${apiBase}/users/me/note_categories?${params.toString()}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      alert(data.detail || '刪除分類失敗');
      return;
    }

    categories.value = Array.isArray(data.categories)
      ? normalizeCategories(data.categories)
      : categories.value.filter(c => c !== cat);

    if (deleteCategoryMode.value === 'delete_notes') {
      notes.value = notes.value.filter(n => (n.category || '其它') !== cat);
    } else {
      notes.value = notes.value.map(n =>
        (n.category || '其它') === cat ? { ...n, category: '其它' } : n
      );
      collapsedCategories.value['其它'] = false;
    }

    if (newNoteCategory.value === cat) {
      newNoteCategory.value = '其它';
    }
    if (editCategory.value === cat) {
      editCategory.value = '其它';
    }
    if (selectedCategory.value === cat) {
      selectedCategory.value = 'ALL';
      router.replace({ path: basePath.value, query: {} });
    }
    if (renamingCategory.value === cat) {
      cancelRenameCategory();
    }

    closeDeleteCategoryModal();
    await fetchSharingData(token);
  } catch (err) {
    console.error(err);
    alert('刪除分類時發生錯誤');
  } finally {
    deletingCategorySaving.value = false;
  }
};

const toggleNote = (id) => {
  const index = expandedNotes.value.indexOf(id);
  if (index === -1) {
    expandedNotes.value.push(id);
  } else {
    expandedNotes.value.splice(index, 1);
  }
};

const toggleCategory = (category) => {
  collapsedCategories.value[category] = !collapsedCategories.value[category];
};

const getNotesByCategory = (category) => {
  return notes.value.filter(n => (n.category || '其它') === category);
};

const visibleCategories = computed(() => {
  if (selectedCategory.value === 'ALL') {
    return categories.value;
  }
  return categories.value.filter(c => c === selectedCategory.value);
});

const syncFromRoute = () => {
  if (route.query.view === 'shared') {
    selectedCategory.value = 'SHARED';
    showAddForm.value = false;
    return;
  }
  const qCat = route.query.category;
  if (typeof qCat === 'string' && qCat.trim() !== '') {
    selectedCategory.value = qCat;
    newNoteCategory.value = qCat;
    collapsedCategories.value[qCat] = false;
    showAddForm.value = false;
  } else {
    selectedCategory.value = 'ALL';
  }
};

const selectCategory = (cat) => {
  selectedCategory.value = cat;
  if (cat === 'SHARED') {
    router.push({ path: basePath.value, query: { view: 'shared' } });
  } else if (cat === 'ALL') {
    router.push({ path: basePath.value });
  } else {
    router.push({ path: basePath.value, query: { category: cat } });
  }
};

useHead({ title: computed(() => pageTitle.value) });

watch(() => [route.query.category, route.query.view], () => {
  syncFromRoute();
});

// Sharing state & helpers
const hasSharedLearningNotes = useState('hasSharedLearningNotes', () => false);
const hasSharedTravelNotes = useState('hasSharedTravelNotes', () => false);
const sharedByMe = ref([]);
const sharedGroups = ref([]);
const shareCandidates = ref([]);
const shareModalOpen = ref(false);
const shareModalScope = ref('category');
const shareModalCategory = ref(null);
const shareModalNoteId = ref(null);
const shareModalLabel = ref('');
const shareTargetUser = ref('');
const sharePermission = ref('read');
const shareSaving = ref(false);
const shareCandidatesError = ref('');

const addingSharedGroupKey = ref(null);
const sharedNewTitle = ref('');
const sharedNewBody = ref('');
const editingSharedKey = ref(null);
const sharedEditTitle = ref('');
const sharedEditBody = ref('');

const sharedNotesTotal = computed(() =>
  sharedGroups.value.reduce((sum, g) => sum + (g.notes ? g.notes.length : 0), 0)
);

const selectedShareOwner = ref('ALL');
const sharedOwners = computed(() => {
  const counts = {};
  for (const g of sharedGroups.value) {
    const owner = g.owner || '';
    if (!owner) continue;
    counts[owner] = (counts[owner] || 0) + (g.notes ? g.notes.length : 0);
  }
  return Object.entries(counts).map(([owner, count]) => ({ owner, count }));
});

const filteredSharedGroups = computed(() => {
  if (selectedShareOwner.value === 'ALL') return sharedGroups.value;
  return sharedGroups.value.filter(g => g.owner === selectedShareOwner.value);
});

// Copy shared notes to personal notebook
const copyModalOpen = ref(false);
const copyModalScope = ref('note');
const copySourceGroup = ref(null);
const copySourceNote = ref(null);
const copyTargetCategory = ref('其它');
const copyCustomCategory = ref('');
const copySaving = ref(false);

const openCopyModal = (scope, group, note = null) => {
  copyModalScope.value = scope;
  copySourceGroup.value = group;
  copySourceNote.value = note;
  const preferredCat = scope === 'category'
    ? (group?.category || '其它')
    : (note?.category || group?.category || '其它');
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
  copySourceNote.value = null;
};

const confirmCopySharedNotes = async () => {
  if (!copySourceGroup.value) return;
  const destCat = copyTargetCategory.value === '__CUSTOM__'
    ? copyCustomCategory.value.trim()
    : copyTargetCategory.value;
  if (!destCat) return;

  copySaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/shared_notes/copy`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        owner: copySourceGroup.value.owner,
        note_type: props.noteType,
        scope: copyModalScope.value,
        category: copyModalScope.value === 'category' ? copySourceGroup.value.category : null,
        note_id: copyModalScope.value === 'note' ? copySourceNote.value?.id : null,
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
    if (Array.isArray(data.notes)) {
      notes.value = [...data.notes, ...notes.value];
      collapsedCategories.value[data.target_category || destCat] = false;
    }
    closeCopyModal();
    alert(`已成功複製 ${data.copied_count || 0} 篇筆記至「${data.target_category || destCat}」！`);
  } catch (err) {
    console.error(err);
    alert('複製筆記時發生錯誤');
  } finally {
    copySaving.value = false;
  }
};

const matchesNoteType = (s) => (s.note_type || 'learning') === props.noteType;

const getCategoryShareCount = (category) =>
  sharedByMe.value.filter(s => matchesNoteType(s) && s.scope === 'category' && s.category === category).length;

const getNoteShareCount = (noteId) =>
  sharedByMe.value.filter(s => matchesNoteType(s) && s.scope === 'note' && s.note_id === noteId).length;

const currentModalShares = computed(() => {
  if (shareModalScope.value === 'category') {
    return sharedByMe.value.filter(s => matchesNoteType(s) && s.scope === 'category' && s.category === shareModalCategory.value);
  }
  return sharedByMe.value.filter(s => matchesNoteType(s) && s.scope === 'note' && s.note_id === shareModalNoteId.value);
});

const fetchSharingData = async (token) => {
  try {
    const [sharesRes, sharedNotesRes, candidatesRes] = await Promise.all([
      fetch(`${apiBase}/users/me/note_shares`, { headers: { 'Authorization': `Bearer ${token}` } }),
      fetch(`${apiBase}/users/me/shared_notes?note_type=${props.noteType}`, { headers: { 'Authorization': `Bearer ${token}` } }),
      fetch(`${apiBase}/users/share_candidates`, { headers: { 'Authorization': `Bearer ${token}` } })
    ]);
    if (sharesRes.ok) {
      const sharesData = await sharesRes.json();
      sharedByMe.value = sharesData.shared_by_me || [];
      const sharedWithMe = sharesData.shared_with_me || [];
      hasSharedLearningNotes.value = sharedWithMe.some(s => (s.note_type || 'learning') === 'learning');
      hasSharedTravelNotes.value = sharedWithMe.some(s => s.note_type === 'travel');
    }
    if (sharedNotesRes.ok) {
      sharedGroups.value = await sharedNotesRes.json();
      sharedGroups.value.forEach(g => {
        if (collapsedCategories.value[g.group_key] === undefined) {
          collapsedCategories.value[g.group_key] = false;
        }
      });
    }
    if (candidatesRes.ok) {
      shareCandidates.value = await candidatesRes.json();
      shareCandidatesError.value = '';
    }
  } catch (err) {
    console.error('Error fetching sharing data:', err);
  }
};

const openShareModal = async (scope, category, noteId, label) => {
  shareModalScope.value = scope;
  shareModalCategory.value = category;
  shareModalNoteId.value = noteId;
  shareModalLabel.value = label;
  shareTargetUser.value = '';
  sharePermission.value = 'read';
  shareCandidatesError.value = '';
  shareModalOpen.value = true;

  if (shareCandidates.value.length === 0) {
    try {
      const token = localStorage.getItem('authToken');
      const res = await fetch(`${apiBase}/users/share_candidates`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        shareCandidates.value = await res.json();
      } else {
        const err = await res.json().catch(() => ({}));
        shareCandidatesError.value = `無法取得使用者清單 (${res.status}${err.detail ? ': ' + err.detail : ''})，請確認後端已重啟`;
      }
    } catch (err) {
      console.error(err);
      shareCandidatesError.value = '無法連線至後端取得使用者清單';
    }
  }
};

const closeShareModal = () => {
  shareModalOpen.value = false;
};

const saveShareRecord = async (targetUser, scope, category, noteId, permission) => {
  shareSaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/note_shares`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        target_user: targetUser,
        scope,
        note_type: props.noteType,
        category,
        note_id: noteId,
        permission
      })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '分享設定失敗');
      return;
    }
    const saved = await res.json();
    const idx = sharedByMe.value.findIndex(s => s.id === saved.id);
    if (idx !== -1) {
      sharedByMe.value[idx] = saved;
    } else {
      sharedByMe.value.push(saved);
    }
  } catch (err) {
    console.error(err);
  } finally {
    shareSaving.value = false;
  }
};

const addShare = async () => {
  if (!shareTargetUser.value) return;
  await saveShareRecord(
    shareTargetUser.value,
    shareModalScope.value,
    shareModalCategory.value,
    shareModalNoteId.value,
    sharePermission.value
  );
  shareTargetUser.value = '';
};

const updateSharePermission = async (share, newPerm) => {
  await saveShareRecord(share.target_user, share.scope, share.category, share.note_id, newPerm);
};

const removeShare = async (shareId) => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/note_shares/${shareId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      sharedByMe.value = sharedByMe.value.filter(s => s.id !== shareId);
    }
  } catch (err) {
    console.error(err);
  }
};

// 筆記 / 分類轉移狀態與函式
const showTransferButtons = ref(false);
const showTransferModal = ref(false);
const transferScope = ref('note');
const transferCategoryTarget = ref('');
const transferNoteTarget = ref(null);
const transferTargetType = ref('travel');
const transferTargetCategories = ref([]);
const transferTargetCategory = ref('其它');
const transferSaving = ref(false);

// 只顯示目標筆記本自身的分類，避免與來源筆記本分類混在一起
const transferCategoryOptions = computed(() => {
  return transferTargetCategories.value.length > 0 ? transferTargetCategories.value : ['其它'];
});

const fetchTargetNotebookCategories = async (notebookType, preferredCat = '') => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/note_categories?note_type=${notebookType}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      const cats = await res.json();
      transferTargetCategories.value = Array.isArray(cats) ? cats : [];
      if (preferredCat && transferTargetCategories.value.includes(preferredCat)) {
        transferTargetCategory.value = preferredCat;
      } else if (transferTargetCategories.value.includes('其它')) {
        transferTargetCategory.value = '其它';
      } else {
        transferTargetCategory.value = transferTargetCategories.value[0] || '其它';
      }
    }
  } catch (err) {
    console.error(err);
  }
};

const onTransferTargetTypeChange = async () => {
  if (transferScope.value === 'note') {
    await fetchTargetNotebookCategories(transferTargetType.value, transferNoteTarget.value?.category || '');
  }
};

const openCategoryTransferModal = (category) => {
  transferScope.value = 'category';
  transferCategoryTarget.value = category;
  transferNoteTarget.value = null;
  transferTargetType.value = targetNotebookOptions.value[0]?.value || '';
  showTransferModal.value = true;
};

const openTransferModal = async (note) => {
  transferScope.value = 'note';
  transferNoteTarget.value = note;
  transferCategoryTarget.value = '';
  transferTargetType.value = targetNotebookOptions.value[0]?.value || '';
  transferTargetCategories.value = [];
  transferTargetCategory.value = '其它';
  showTransferModal.value = true;
  if (transferTargetType.value) {
    await fetchTargetNotebookCategories(transferTargetType.value, note.category || '');
  }
};

const confirmTransfer = async () => {
  if (!transferTargetType.value) return;
  if (transferScope.value === 'category' && !transferCategoryTarget.value) return;
  if (transferScope.value === 'note' && !transferNoteTarget.value) return;

  transferSaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const payload = transferScope.value === 'category'
      ? {
          scope: 'category',
          source_type: props.noteType,
          target_type: transferTargetType.value,
          category: transferCategoryTarget.value
        }
      : {
          scope: 'note',
          source_type: props.noteType,
          target_type: transferTargetType.value,
          note_id: transferNoteTarget.value.id,
          target_category: transferTargetCategory.value
        };

    const res = await fetch(`${apiBase}/users/me/notes/transfer`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(payload)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const detail = typeof data.detail === 'string' ? data.detail : '';
      alert(detail || `轉移失敗 (${res.status})`);
      return;
    }
    if (transferScope.value === 'category' && selectedCategory.value === transferCategoryTarget.value) {
      selectedCategory.value = 'ALL';
    }
    showTransferModal.value = false;
    transferNoteTarget.value = null;
    transferCategoryTarget.value = '';
    await fetchNotes();
  } catch (err) {
    console.error(err);
    alert(`轉移失敗: ${err?.message || err}`);
  } finally {
    transferSaving.value = false;
  }
};

const toggleSharedAddForm = (groupKey) => {
  addingSharedGroupKey.value = addingSharedGroupKey.value === groupKey ? null : groupKey;
  sharedNewTitle.value = '';
  sharedNewBody.value = '';
};

const addSharedNote = async (group) => {
  if (!sharedNewTitle.value) return;
  saving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/shared_notes/${encodeURIComponent(group.owner)}/notes?note_type=${group.note_type || 'learning'}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        title: sharedNewTitle.value,
        body: sharedNewBody.value,
        category: group.category
      })
    });
    if (res.ok) {
      const created = await res.json();
      group.notes.unshift(created);
      expandedNotes.value.push(`${created.owner}:${created.id}`);
      addingSharedGroupKey.value = null;
      sharedNewTitle.value = '';
      sharedNewBody.value = '';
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

const startSharedEdit = (note) => {
  editingSharedKey.value = `${note.owner}:${note.id}`;
  sharedEditTitle.value = note.title;
  sharedEditBody.value = note.body;
};

const cancelSharedEdit = () => {
  editingSharedKey.value = null;
  sharedEditTitle.value = '';
  sharedEditBody.value = '';
};

const saveSharedEdit = async (note) => {
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/shared_notes/${encodeURIComponent(note.owner)}/${note.id}?note_type=${note.note_type || 'learning'}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        title: sharedEditTitle.value,
        body: sharedEditBody.value
      })
    });
    if (res.ok) {
      const updated = await res.json();
      note.title = updated.title;
      note.body = updated.body;
      note.updated_at = updated.updated_at;
      note.last_edited_by = updated.last_edited_by;
      cancelSharedEdit();
    } else {
      const err = await res.json().catch(() => ({}));
      alert(err.detail || '儲存失敗');
    }
  } catch (err) {
    console.error(err);
  }
};

const normalizeCategories = (list) => {
  const custom = (Array.isArray(list) ? list : []).filter(c => c !== '其它');
  return [...custom, '其它'];
};

const fetchCategories = async (token) => {
  try {
    const response = await fetch(`${apiBase}/users/me/note_categories?note_type=${props.noteType}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (response.ok) {
      categories.value = normalizeCategories(await response.json());
      categories.value.forEach(c => {
        if (collapsedCategories.value[c] === undefined) {
          collapsedCategories.value[c] = false;
        }
      });
    }
  } catch (err) {
    console.error(err);
  }
};

const addCategory = async () => {
  const catName = newCategoryName.value.trim();
  if (catName && !categories.value.includes(catName)) {
    categories.value = normalizeCategories([...categories.value, catName]);
    collapsedCategories.value[catName] = false;
    newCategoryName.value = '';
    
    try {
      const token = localStorage.getItem('authToken');
      await fetch(`${apiBase}/users/me/note_categories?note_type=${props.noteType}`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(categories.value)
      });
    } catch (err) {
      console.error(err);
    }
  }
};

const saveCategoriesOrder = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await fetch(`${apiBase}/users/me/note_categories?note_type=${props.noteType}`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(categories.value)
    });
  } catch (err) {
    console.error(err);
  }
};

const moveCategoryUp = (index) => {
  if (index > 0 && categories.value[index] !== '其它') {
    const temp = categories.value[index];
    categories.value[index] = categories.value[index - 1];
    categories.value[index - 1] = temp;
    saveCategoriesOrder();
  }
};

const moveCategoryDown = (index) => {
  if (index < categories.value.length - 1 && categories.value[index] !== '其它' && categories.value[index + 1] !== '其它') {
    const temp = categories.value[index];
    categories.value[index] = categories.value[index + 1];
    categories.value[index + 1] = temp;
    saveCategoriesOrder();
  }
};

const saveNotesOrder = async () => {
  const token = localStorage.getItem('authToken');
  const res = await fetch(`${apiBase}/users/me/notes/reorder?note_type=${props.noteType}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ note_ids: notes.value.map(n => n.id) })
  });
  if (!res.ok) {
    throw new Error('Failed to save notes order');
  }
};

const moveNoteInCategory = async (category, noteIndex, direction) => {
  const catNotes = getNotesByCategory(category);
  const targetIndex = noteIndex + direction;
  if (targetIndex < 0 || targetIndex >= catNotes.length) return;

  const noteA = catNotes[noteIndex];
  const noteB = catNotes[targetIndex];
  const idxA = notes.value.findIndex(n => n.id === noteA.id);
  const idxB = notes.value.findIndex(n => n.id === noteB.id);
  if (idxA === -1 || idxB === -1) return;

  const previous = [...notes.value];
  const updated = [...notes.value];
  updated[idxA] = noteB;
  updated[idxB] = noteA;
  notes.value = updated;

  try {
    await saveNotesOrder();
  } catch (err) {
    console.error(err);
    notes.value = previous;
  }
};

// --- Batch Sort Modal ---
const sortModalOpen = ref(false);
const sortTargetCategory = ref('');
const sortDraftNotes = ref([]);
const sortSaving = ref(false);
const sortDragIndex = ref(null);
const sortDragOverIndex = ref(null);

const openSortModal = (category) => {
  const catNotes = getNotesByCategory(category);
  if (catNotes.length <= 1) return;
  sortTargetCategory.value = category;
  sortDraftNotes.value = [...catNotes];
  sortDragIndex.value = null;
  sortDragOverIndex.value = null;
  sortModalOpen.value = true;
};

const closeSortModal = () => {
  sortModalOpen.value = false;
  sortTargetCategory.value = '';
  sortDraftNotes.value = [];
  sortDragIndex.value = null;
  sortDragOverIndex.value = null;
};

const moveSortDraftItem = (fromIdx, toIdx) => {
  if (toIdx < 0 || toIdx >= sortDraftNotes.value.length || fromIdx === toIdx) return;
  const list = [...sortDraftNotes.value];
  const [moved] = list.splice(fromIdx, 1);
  list.splice(toIdx, 0, moved);
  sortDraftNotes.value = list;
};

const onSortDragStart = (idx) => {
  sortDragIndex.value = idx;
};

const onSortDragOver = (idx) => {
  sortDragOverIndex.value = idx;
};

const onSortDrop = (targetIdx) => {
  const fromIdx = sortDragIndex.value;
  if (fromIdx !== null && fromIdx !== targetIdx) {
    moveSortDraftItem(fromIdx, targetIdx);
  }
  sortDragIndex.value = null;
  sortDragOverIndex.value = null;
};

const onSortDragEnd = () => {
  sortDragIndex.value = null;
  sortDragOverIndex.value = null;
};

const quickSortDraft = (mode) => {
  const list = [...sortDraftNotes.value];
  if (mode === 'title_asc') {
    list.sort((a, b) => (a.title || '').localeCompare(b.title || '', 'zh-Hant', { numeric: true }));
  } else if (mode === 'title_desc') {
    list.sort((a, b) => (b.title || '').localeCompare(a.title || '', 'zh-Hant', { numeric: true }));
  } else if (mode === 'updated_desc') {
    list.sort((a, b) => new Date(b.updated_at || 0).getTime() - new Date(a.updated_at || 0).getTime());
  } else if (mode === 'updated_asc') {
    list.sort((a, b) => new Date(a.updated_at || 0).getTime() - new Date(b.updated_at || 0).getTime());
  } else if (mode === 'reverse') {
    list.reverse();
  }
  sortDraftNotes.value = list;
};

const confirmSortOrder = async () => {
  const cat = sortTargetCategory.value;
  if (!cat || sortDraftNotes.value.length === 0) return;

  const previous = [...notes.value];
  const draftQueue = [...sortDraftNotes.value];
  const updated = notes.value.map((n) => {
    if ((n.category || '其它') === cat && draftQueue.length > 0) {
      return draftQueue.shift();
    }
    return n;
  });

  notes.value = updated;
  sortSaving.value = true;
  try {
    await saveNotesOrder();
    closeSortModal();
  } catch (err) {
    console.error(err);
    notes.value = previous;
    alert('儲存排序失敗，請稍後再試');
  } finally {
    sortSaving.value = false;
  }
};

const fetchUserTransferSetting = async (token) => {
  try {
    const res = await fetch(`${apiBase}/users/me/`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      const me = await res.json();
      showTransferButtons.value = Boolean(me?.settings?.spare_setting1);
    }
  } catch (err) {
    console.error(err);
  }
};

const fetchNotes = async () => {
  loading.value = true;
  try {
    const token = localStorage.getItem('authToken');
    await Promise.all([fetchCategories(token), fetchUserTransferSetting(token)]);
    const response = await fetch(`${apiBase}/users/me/notes?note_type=${props.noteType}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!response.ok) throw new Error('Failed to fetch notes');
    notes.value = await response.json();
    await fetchSharingData(token);
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  syncFromRoute();
  fetchNotes();
});

const renderMarkdown = (text) => {
  if (!text) return '';
  return marked.parse(text);
};

// --- JSON Export / Import ---
const IMPORT_FORMAT_EXAMPLE = JSON.stringify([
  {
    title: '筆記標題 1',
    category: '工作',
    body: '# 大標題\n\n支援 **Markdown** 內容與清單：\n- 項目 A\n- 項目 B'
  },
  {
    title: '筆記標題 2（省略 category 會歸入預設分類）',
    body: '快速建立筆記內容...'
  }
], null, 2);

const importModalOpen = ref(false);
const importRawText = ref('');
const importFileName = ref('');
const importCategoryMode = ref('from_json');
const importTargetCategory = ref('其它');
const importingSaving = ref(false);
const showImportFormatHelp = ref(false);
const importExampleCopied = ref(false);

const sanitizeFilename = (name) => {
  return String(name || 'notes').replace(/[\\/:*?"<>|]+/g, '_').trim() || 'notes';
};

const exportNotesJson = async (scope, category = null, note = null) => {
  try {
    const token = localStorage.getItem('authToken');
    const params = new URLSearchParams({
      note_type: props.noteType,
      scope
    });
    if (scope === 'category' && category) {
      params.set('category', category);
    }
    if (scope === 'note' && note?.id) {
      params.set('note_id', note.id);
    }

    const res = await fetch(`${apiBase}/users/me/notes/export?${params.toString()}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      alert(`匯出失敗：${err.detail || res.statusText}`);
      return;
    }

    const data = await res.json();
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    const dateTag = new Date().toISOString().slice(0, 10);
    const prefix = props.noteType === 'travel' ? '旅遊筆記' : '學習筆記';
    let filename = `${prefix}_全部_${dateTag}.json`;
    if (scope === 'category') {
      filename = `${prefix}_${sanitizeFilename(category)}_${dateTag}.json`;
    } else if (scope === 'note') {
      filename = `${sanitizeFilename(note?.title || 'note')}_${dateTag}.json`;
    }
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  } catch (err) {
    console.error(err);
    alert('匯出 JSON 時發生錯誤');
  }
};

const openImportModal = () => {
  importRawText.value = '';
  importFileName.value = '';
  importCategoryMode.value = 'from_json';
  importTargetCategory.value = (selectedCategory.value !== 'ALL' && selectedCategory.value !== 'SHARED')
    ? selectedCategory.value
    : '其它';
  showImportFormatHelp.value = false;
  importExampleCopied.value = false;
  importModalOpen.value = true;
};

const closeImportModal = () => {
  importModalOpen.value = false;
};

const handleImportFileUpload = (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  importFileName.value = file.name;
  const reader = new FileReader();
  reader.onload = () => {
    importRawText.value = String(reader.result || '');
  };
  reader.onerror = () => {
    alert('讀取檔案失敗');
  };
  reader.readAsText(file, 'utf-8');
  e.target.value = '';
};

const copyImportExample = async () => {
  try {
    await navigator.clipboard.writeText(IMPORT_FORMAT_EXAMPLE);
    importExampleCopied.value = true;
    setTimeout(() => {
      importExampleCopied.value = false;
    }, 2000);
  } catch {
    alert('複製失敗，請手動選取範例文字');
  }
};

const parsedImportPreview = computed(() => {
  const raw = importRawText.value.trim();
  if (!raw) return { items: [], error: '' };
  try {
    const parsed = JSON.parse(raw);
    let rawItems = [];
    if (Array.isArray(parsed)) {
      rawItems = parsed;
    } else if (parsed && typeof parsed === 'object') {
      if (Array.isArray(parsed.notes)) {
        rawItems = parsed.notes;
      } else if (typeof parsed.title === 'string') {
        rawItems = [parsed];
      } else {
        return { items: [], error: 'JSON 物件需包含 "notes" 陣列，或單篇筆記的 "title" 欄位' };
      }
    } else {
      return { items: [], error: '最外層必須是 JSON 陣列或物件' };
    }

    if (rawItems.length === 0) {
      return { items: [], error: '筆記清單為空，沒有可匯入的筆記' };
    }

    const items = [];
    for (let i = 0; i < rawItems.length; i++) {
      const entry = rawItems[i];
      if (!entry || typeof entry !== 'object') {
        return { items: [], error: `第 ${i + 1} 筆資料不是有效的物件` };
      }
      const title = typeof entry.title === 'string' ? entry.title.trim() : '';
      if (!title) {
        return { items: [], error: `第 ${i + 1} 筆缺少必填的 "title"（字串）` };
      }
      items.push({
        title,
        body: typeof entry.body === 'string' ? entry.body : (entry.body != null ? String(entry.body) : ''),
        category: typeof entry.category === 'string' ? entry.category.trim() : ''
      });
    }
    return { items, error: '' };
  } catch (err) {
    return { items: [], error: `JSON 語法錯誤：${err.message}` };
  }
});

const confirmImportNotes = async () => {
  if (parsedImportPreview.value.error || parsedImportPreview.value.items.length === 0) return;
  importingSaving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const res = await fetch(`${apiBase}/users/me/notes/import?note_type=${props.noteType}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        notes: parsedImportPreview.value.items,
        category_mode: importCategoryMode.value,
        target_category: importTargetCategory.value || '其它'
      })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(`匯入失敗：${data.detail || res.statusText}`);
      return;
    }

    if (Array.isArray(data.categories)) {
      categories.value = data.categories;
    }
    if (Array.isArray(data.notes)) {
      notes.value = [...data.notes, ...notes.value];
      for (const n of data.notes) {
        collapsedCategories.value[n.category || '其它'] = false;
      }
    }
    closeImportModal();
    alert(`成功匯入 ${data.imported_count || 0} 篇筆記！`);
  } catch (err) {
    console.error(err);
    alert('匯入時發生錯誤');
  } finally {
    importingSaving.value = false;
  }
};

// --- PDF Export (Print Layout) ---
const escapeHtml = (str) => {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
};

const renderMarkdownForPrint = (text) => {
  const html = renderMarkdown(text || '');
  const base = apiBase.replace(/\/+$/, '');
  return html.replace(/(<img\b[^>]*?\bsrc=["'])(\/static\/[^"']+)(["'])/gi, `$1${base}$2$3`);
};

const buildNotePrintHtml = (note, showCategoryBadge = false) => {
  const updatedStr = note.updated_at ? new Date(note.updated_at).toLocaleString() : '';
  const catBadge = showCategoryBadge && note.category
    ? `<span class="meta-badge">${escapeHtml(note.category)}</span>`
    : '';
  const editedBy = note.last_edited_by ? ` · 最後編輯：${escapeHtml(note.last_edited_by)}` : '';
  return `
    <article class="note-article">
      <header class="note-header">
        <div class="note-title-row">
          <h2 class="note-title">${escapeHtml(note.title || '未命名筆記')}</h2>
          ${catBadge}
        </div>
        <div class="note-meta">最後更新：${escapeHtml(updatedStr)}${editedBy}</div>
      </header>
      <div class="markdown-body">${renderMarkdownForPrint(note.body)}</div>
    </article>
  `;
};

const openPrintPreview = (docTitle, bodyHtml) => {
  const iframe = document.createElement('iframe');
  iframe.style.position = 'fixed';
  iframe.style.right = '0';
  iframe.style.bottom = '0';
  iframe.style.width = '0';
  iframe.style.height = '0';
  iframe.style.border = '0';
  iframe.setAttribute('aria-hidden', 'true');
  document.body.appendChild(iframe);

  const fullHtml = `<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8" />
  <title>${escapeHtml(docTitle)}</title>
  <style>
    @page { size: A4; margin: 16mm; }
    * { box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", "Segoe UI", sans-serif;
      color: #1f2937;
      line-height: 1.65;
      font-size: 11pt;
      margin: 0;
      padding: 0;
    }
    .doc-banner {
      border-bottom: 2px solid #374151;
      padding-bottom: 10px;
      margin-bottom: 20px;
    }
    .doc-banner h1 {
      margin: 0 0 4px 0;
      font-size: 18pt;
      color: #111827;
    }
    .doc-banner .doc-sub {
      font-size: 9pt;
      color: #6b7280;
    }
    .note-article {
      margin-bottom: 24px;
      padding-bottom: 18px;
      border-bottom: 1px dashed #d1d5db;
    }
    .note-article:last-child {
      border-bottom: none;
    }
    .note-header {
      margin-bottom: 12px;
      page-break-after: avoid;
    }
    .note-title-row {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .note-title {
      margin: 0;
      font-size: 15pt;
      color: #111827;
    }
    .meta-badge {
      display: inline-block;
      background: #e5e7eb;
      color: #374151;
      font-size: 8.5pt;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
    }
    .note-meta {
      font-size: 8.5pt;
      color: #6b7280;
      margin-top: 3px;
    }
    .markdown-body h1 { font-size: 15pt; font-weight: 700; margin: 1em 0 0.4em; page-break-after: avoid; }
    .markdown-body h2 { font-size: 13pt; font-weight: 700; margin: 0.9em 0 0.4em; page-break-after: avoid; }
    .markdown-body h3 { font-size: 11.5pt; font-weight: 700; margin: 0.8em 0 0.3em; page-break-after: avoid; }
    .markdown-body p { margin: 0 0 0.8em; }
    .markdown-body ul { list-style-type: disc; padding-left: 1.8em; margin: 0 0 0.8em; }
    .markdown-body ol { list-style-type: decimal; padding-left: 1.8em; margin: 0 0 0.8em; }
    .markdown-body li { margin-bottom: 0.3em; }
    .markdown-body blockquote {
      border-left: 4px solid #cbd5e1;
      padding-left: 12px;
      color: #475569;
      margin: 0 0 0.8em;
    }
    .markdown-body code {
      background-color: #f1f5f9;
      padding: 1px 4px;
      border-radius: 3px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.9em;
    }
    .markdown-body pre {
      background-color: #f8fafc;
      border: 1px solid #e2e8f0;
      padding: 10px 12px;
      border-radius: 6px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
      page-break-inside: avoid;
      margin: 0 0 0.9em;
    }
    .markdown-body pre code {
      background-color: transparent;
      padding: 0;
      font-size: 8.8pt;
    }
    .markdown-body table {
      width: 100%;
      border-collapse: collapse;
      margin: 0 0 0.9em;
      font-size: 9.5pt;
      page-break-inside: avoid;
    }
    .markdown-body th, .markdown-body td {
      border: 1px solid #d1d5db;
      padding: 6px 8px;
      text-align: left;
    }
    .markdown-body th {
      background-color: #f3f4f6;
      font-weight: 700;
    }
    .markdown-body img {
      max-width: 100%;
      height: auto;
      border-radius: 4px;
      margin: 8px 0;
      page-break-inside: avoid;
    }
    .markdown-body a { color: #2563eb; text-decoration: underline; }
  </style>
</head>
<body>${bodyHtml}</body>
</html>`;

  const doc = iframe.contentWindow?.document;
  if (!doc) {
    document.body.removeChild(iframe);
    alert('無法開啟列印視窗');
    return;
  }
  doc.open();
  doc.write(fullHtml);
  doc.close();

  const cleanup = () => {
    setTimeout(() => {
      if (iframe.parentNode) {
        document.body.removeChild(iframe);
      }
    }, 500);
  };

  const triggerPrint = () => {
    const win = iframe.contentWindow;
    if (!win) {
      cleanup();
      return;
    }
    win.focus();
    win.print();
    cleanup();
  };

  const imgs = Array.from(doc.querySelectorAll('img'));
  if (imgs.length === 0) {
    setTimeout(triggerPrint, 120);
    return;
  }

  let printed = false;
  const runOnce = () => {
    if (printed) return;
    printed = true;
    triggerPrint();
  };

  const imgPromises = imgs.map((img) => {
    if (img.complete) return Promise.resolve();
    return new Promise((resolve) => {
      img.addEventListener('load', resolve, { once: true });
      img.addEventListener('error', resolve, { once: true });
    });
  });

  Promise.race([
    Promise.all(imgPromises),
    new Promise((resolve) => setTimeout(resolve, 4000))
  ]).then(runOnce);
};

const exportNotePdf = (note) => {
  const notebookLabel = note.note_type === 'travel' || props.noteType === 'travel' ? '旅遊筆記' : '學習筆記';
  const html = buildNotePrintHtml(note, true);
  openPrintPreview(`${notebookLabel} - ${note.title || '筆記'}`, html);
};

const exportCategoryPdf = (category) => {
  const catNotes = getNotesByCategory(category);
  if (catNotes.length === 0) return;
  const notebookLabel = props.noteType === 'travel' ? '旅遊筆記' : '學習筆記';
  const banner = `
    <div class="doc-banner">
      <h1>${escapeHtml(notebookLabel)} — ${escapeHtml(category)}</h1>
      <div class="doc-sub">共 ${catNotes.length} 篇筆記 · 匯出時間：${escapeHtml(new Date().toLocaleString())}</div>
    </div>
  `;
  const articlesHtml = catNotes.map((n) => buildNotePrintHtml(n, false)).join('');
  openPrintPreview(`${notebookLabel}_${category}`, banner + articlesHtml);
};

const exportSharedGroupPdf = (group) => {
  if (!group?.notes?.length) return;
  const notebookLabel = group.note_type === 'travel' ? '旅遊筆記' : '學習筆記';
  const banner = `
    <div class="doc-banner">
      <h1>${escapeHtml(group.title)}（來自 ${escapeHtml(group.owner)}）</h1>
      <div class="doc-sub">${escapeHtml(notebookLabel)} · 共 ${group.notes.length} 篇筆記 · 匯出時間：${escapeHtml(new Date().toLocaleString())}</div>
    </div>
  `;
  const articlesHtml = group.notes.map((n) => buildNotePrintHtml(n, false)).join('');
  openPrintPreview(`${group.owner}_${group.title}`, banner + articlesHtml);
};

const uploadImage = async (e, mode) => {
  const file = e.target.files[0];
  if (!file) return;
  
  uploadingImg.value = true;
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${apiBase}/users/me/upload_note_image`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    });
    
    if (response.ok) {
      const data = await response.json();
      const imgMarkdown = `\n![Image](${data.url})\n`;
      
      if (mode === 'new') {
        newNoteBody.value += imgMarkdown;
      } else if (mode === 'edit') {
        editBody.value += imgMarkdown;
      } else if (mode === 'shared_edit') {
        sharedEditBody.value += imgMarkdown;
      }
    } else {
      const err = await response.json();
      alert(`Upload failed: ${err.detail}`);
    }
  } catch (err) {
    console.error(err);
    alert('Upload error');
  } finally {
    uploadingImg.value = false;
    e.target.value = ''; // Reset input
  }
};

const addNote = async () => {
  if (!newNoteTitle.value) return;
  
  saving.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${apiBase}/users/me/notes?note_type=${props.noteType}`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ 
        title: newNoteTitle.value, 
        body: newNoteBody.value,
        category: newNoteCategory.value
      })
    });
    
    if (response.ok) {
      const newNote = await response.json();
      notes.value.unshift(newNote);
      expandedNotes.value.push(newNote.id);
      
      // Auto expand the category it belongs to
      collapsedCategories.value[newNote.category || '其它'] = false;
      
      newNoteTitle.value = '';
      newNoteBody.value = '';
      newNoteCategory.value = selectedCategory.value !== 'ALL' ? selectedCategory.value : '其它';
      showAddForm.value = false;
    }
  } catch (err) {
    console.error(err);
  } finally {
    saving.value = false;
  }
};

const startEdit = (note) => {
  editingNoteId.value = note.id;
  editTitle.value = note.title;
  editBody.value = note.body;
  editCategory.value = note.category || '其它';
};

const cancelEdit = () => {
  editingNoteId.value = null;
  editTitle.value = '';
  editBody.value = '';
  editCategory.value = '';
};

const saveEdit = async (note) => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${apiBase}/users/me/notes/${note.id}?note_type=${props.noteType}`, {
      method: 'PUT',
      headers: { 
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ 
        title: editTitle.value, 
        body: editBody.value,
        category: editCategory.value
      })
    });
    
    if (response.ok) {
      const updatedNote = await response.json();
      const idx = notes.value.findIndex(n => n.id === note.id);
      if (idx !== -1) {
        notes.value[idx] = updatedNote;
      }
      collapsedCategories.value[updatedNote.category || '其它'] = false;
      cancelEdit();
    }
  } catch (err) {
    console.error(err);
  }
};

const deleteNote = async (id) => {
  if (!confirm("Are you sure you want to delete this note?")) return;
  
  try {
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${apiBase}/users/me/notes/${id}?note_type=${props.noteType}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    
    if (response.ok) {
      notes.value = notes.value.filter(n => n.id !== id);
    }
  } catch (err) {
    console.error(err);
  }
};

</script>

<style scoped>
/* Basic markdown styling */
.markdown-body :deep(h1) { font-size: 2em; font-weight: bold; margin-bottom: 0.5em; }
.markdown-body :deep(h2) { font-size: 1.5em; font-weight: bold; margin-bottom: 0.5em; }
.markdown-body :deep(h3) { font-size: 1.17em; font-weight: bold; margin-bottom: 0.5em; }
.markdown-body :deep(p) { margin-bottom: 1em; line-height: 1.6; }
.markdown-body :deep(ul) { list-style-type: disc; padding-left: 2em; margin-bottom: 1em; }
.markdown-body :deep(ol) { list-style-type: decimal; padding-left: 2em; margin-bottom: 1em; }
.markdown-body :deep(li) { margin-bottom: 0.5em; display: list-item; }
.markdown-body :deep(blockquote) { border-left: 4px solid #e2e8f0; padding-left: 1em; color: #4a5568; margin-bottom: 1em; }
.markdown-body :deep(code) { background-color: #f1f5f9; padding: 0.2em 0.4em; border-radius: 3px; font-family: monospace; font-size: 0.9em; }
.markdown-body :deep(pre) { background-color: #f8fafc; padding: 1em; border-radius: 5px; overflow-x: auto; margin-bottom: 1em; }
.markdown-body :deep(pre code) { background-color: transparent; padding: 0; font-size: 0.85em; }
.markdown-body :deep(img) { max-width: 100%; height: auto; border-radius: 5px; margin: 1em 0; }
.markdown-body :deep(a) { color: #3182ce; text-decoration: underline; }
</style>
