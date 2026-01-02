<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import Global from '@/pages/superAdmin/default/globalFileForPropertyValues.vue';
import axios from 'axios';
import appConfig from '@/services/appConfig';

const currentTab = ref(null);
const totalPage = ref(1);
const totalUsers = ref('All');
const options = ref({
  page: 1,
  itemsPerPage: -1,
  page_size: -1,
  sortBy: [],
  groupBy: []
});

const DYNAMIC_COMPONENTS = ref({});
const moduleItems = ref([]);

// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');
if (!rawToken) {
  throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
  accessToken = JSON.parse(rawToken);
} catch (e) {
  accessToken = rawToken; // If it's not JSON, use directly
}


// Fetch dynamic modules
const fetchAllDynamicModules = async () => {
  try {
    const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, {
      options: options.value,
      page_size: options.value.itemsPerPage || -1,
      page: options.value.page || 1,
      created_by: appConfig.USER_ID,
    },
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );

    if (response.status === 200) {
      moduleItems.value = response.data.results;
      DYNAMIC_COMPONENTS.value = response.data.formatted_results || {};

      totalUsers.value = response.data.total_count;
      totalPage.value = response.data.pages;

      // Set the first available tab as the default
      if (!currentTab.value) {
        const firstTab = Object.keys(DYNAMIC_COMPONENTS.value)[0];
        if (firstTab) {
          currentTab.value = firstTab;
        }
      }
    }
  } catch (error) {
    console.log(error);
  }
};

// Call API when component is mounted
onMounted(fetchAllDynamicModules);

// Watch for tab changes and fetch fresh data
watch(currentTab, async (newTab, oldTab) => {
  if (newTab && newTab !== oldTab) {
    await fetchAllDynamicModules();
  }
});

const items = computed(() => Object.keys(DYNAMIC_COMPONENTS.value));

</script>

<template>
  <VCard>
    <!-- <VContainer> -->
    <VRow>
      <!-- Tabs Column -->
      <VCol cols="3">
        <VTabs v-model="currentTab" direction="vertical">
          <VTab v-for="item in items" :key="item" :value="item">
            {{ item }}
          </VTab>
        </VTabs>
      </VCol>

      <!-- Content Column -->
      <VCol cols="9">
        <VCardText>
          <VWindow v-model="currentTab">
            <VWindowItem v-for="item in items" :key="item" :value="item">
              <Global :moduleData="DYNAMIC_COMPONENTS[item]" :allModuledata="moduleItems" />
            </VWindowItem>
          </VWindow>
        </VCardText>
      </VCol>
    </VRow>
    <!-- </VContainer> -->
  </VCard>
</template>

<style lang="scss"></style>

<!-- <script setup>
import { ref, computed, watch } from 'vue';
import Global from '@/pages/superAdmin/default/global.vue';
import axios from 'axios';


const currentTab = ref(null);

const totalPage = ref(1)
const totalUsers = ref('All')
const options = ref({
  page: 1,
  itemsPerPage: -1,
  page_size: -1,
  sortBy: [],
  groupBy: []

})

const DYNAMIC_COMPONENTS = ref({
 
});

const moduleItems = ref([])

const fetchAllDynamicModules = async () => {
  try {
    const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, {
      options: options.value,
      page_size: options.value.itemsPerPage || -1,
      page: options.value.page || 1,
    })
    if (response.status === 200) {

      moduleItems.value = response.data.results
      DYNAMIC_COMPONENTS.value = response.data.formatted_results || {}

      totalUsers.value = response.data.total_count;
      totalPage.value = response.data.pages;

      // Set the first available tab as the default
      const firstTab = Object.keys(DYNAMIC_COMPONENTS.value)[0];
      if (firstTab) {
        currentTab.value = firstTab;
      }

    }
  } catch (error) {
    console.log(error);

  }
}

onMounted(fetchAllDynamicModules);

const items = computed(() => Object.keys(DYNAMIC_COMPONENTS.value));


// const currentValue = computed(() => {
//   return DYNAMIC_COMPONENTS.value[currentTab.value]?.value || '';
// });
</script> -->
<!-- <template>
  <VCard>
    <div class="d-flex">

      <VTabs v-model="currentTab" direction="vertical" class="me-4">
        <VTab v-for="item in items" :key="item" :value="item">
          {{ item }}
        </VTab>
      </VTabs>

      <VCardText>
        <VWindow style="overflow: visible !important;" v-model="currentTab">
          <VWindowItem v-for="item in items" :key="item" :value="item">
            <Global :moduleData="DYNAMIC_COMPONENTS[item]" :allModuledata="moduleItems" />
          </VWindowItem>
        </VWindow>
      </VCardText>
    </div>
  </VCard>
</template> -->
