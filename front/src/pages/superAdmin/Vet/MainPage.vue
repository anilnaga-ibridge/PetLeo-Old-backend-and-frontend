<script setup>
import { ref } from 'vue'

// Components
import PropertyValues from '@/pages/superAdmin/default/createValuesForParams.vue'
import Properties from '@/pages/superAdmin/Vet/DynamicModuleTabs.vue'
import AddNewDynamicModuleDialogue from '@/views/superAdmin/AddNewDynamicModuleDialogue.vue'
import DynamicModuleTable from '@/pages/superAdmin/Vet/CreateDynamicModule.vue'

// Dialog visibility control
const isDialogOpen = ref(false)
const isModulePageOpen = ref(false)
const isDeleteDialogVisible = ref(false)

// Tabs
const currentTab = ref('Properties')
const items = ['Properties', 'Property Values']

const router = useRouter()

const openDynamicModuleList = () => {
  router.push({ name: 'superAdmin-Vet-CreateDynamicModule' })
}

</script>

<template>
  <section>
    <div>
      <VCard>
        <VCardText class="d-flex justify-space-between align-center">
          <!-- Add New Module Button -->
          <VBtn color="primary" @click="isDialogOpen = true">
            Add New Module
          </VBtn>

          <div style="margin-left: 10px !important">
            <IconBtn @click="openDynamicModuleList()">
              <VIcon icon="tabler-settings-filled" />
            </IconBtn>
          </div>

          <!-- Tabs -->
          <VTabs style="margin-left: 85px;" v-model="currentTab" grow>
            <VTab v-for="item in items" :key="item" :value="item">
              {{ item }}
            </VTab>
          </VTabs>
        </VCardText>

        <!-- Tab Content -->
        <VCardText>
          <VWindow v-model="currentTab">
            <VWindowItem value="Properties">
              <Properties />
            </VWindowItem>

            <VWindowItem value="Property Values">
              <PropertyValues />
            </VWindowItem>
          </VWindow>
        </VCardText>

        <!-- Add New Module Dialog -->
        <AddNewDynamicModuleDialogue v-model:isDialogOpen="isDialogOpen" />
      </VCard>

      <VDialog v-model="isDeleteDialogVisible" max-width="400px">
        <VCard>
          <VCardTitle class="headline">Confirm Deletion</VCardTitle>
          <VCardText>Are you sure you want to delete this boarder?</VCardText>
          <VCardActions>
            <VSpacer />
            <VBtn color="primary" text @click="isDeleteDialogVisible = false">
              Cancel
            </VBtn>
            <VBtn color="error" text @click="deleteEmployee">
              Delete
            </VBtn>
          </VCardActions>
        </VCard>
      </VDialog>
      
    </div>
  </section>
  <DynamicModuleTable v-if="isModulePageOpen"/>
</template>
