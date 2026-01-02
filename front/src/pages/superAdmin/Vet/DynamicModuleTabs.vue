<script setup>
import { ref, computed, watch } from 'vue';
import GlobalFile from './globalFileForProperties.vue';
import axios from 'axios';
import appConfig from '@/services/appConfig';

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

const DYNAMIC_COMPONENTS = ref({});
const moduleItems = ref([])
let accessToken;
const fetchAllDynamicModules = async () => {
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
  try {
    const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, {
      options: options.value,
      page_size: options.value.itemsPerPage || -1,
      page: options.value.page || 1,
      created_by: appConfig.USER_ID

    },
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    )
    if (response.status === 200) {
      console.log('fetchAllDynamicModules-response:', response);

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

const currentValue = computed(() => {
  return DYNAMIC_COMPONENTS.value[currentTab.value]?.value || '';
});
</script>

<template>
  <VCard>
    <!-- <VContainer> -->
    <VRow>
      <VCol cols="3">
        <!-- Vertical Tabs -->
        <VTabs v-model="currentTab" direction="vertical">
          <VTab v-for="item in items" :key="item" :value="item">
            {{ item }}
            <!-- <VCheckbox v-model="uu"/> -->
          </VTab>
        </VTabs>
      </VCol>

      <VCol cols="9">
        <!-- Dynamic Component Display -->
        <VCardText>
          <VWindow v-model="currentTab">
            <VWindowItem v-for="item in items" :key="item" :value="item">
              <GlobalFile :moduleData="DYNAMIC_COMPONENTS[item]" :allModuledata="moduleItems" />
            </VWindowItem>
          </VWindow>
        </VCardText>
      </VCol>
    </VRow>
    <!-- </VContainer> -->
  </VCard>
</template>


<style lang="scss"></style>
