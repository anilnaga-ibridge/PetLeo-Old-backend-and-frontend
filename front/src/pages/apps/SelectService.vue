<script setup>
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

import { useCalendarStore } from '@/views/apps/calendar/useCalendarStore'
import SelectBoarderCustomerDrawer from '@/views/services/Boarding/selectBoarderCustomerDrawer.vue'
import SelectDaycareCustomerDrawer from '@/views/services/Daycare/SelectDaycareCustomerDrawer.vue'
import SelectGroomingCustomerDrawer from '@/views/services/Grooming/SelectGroomingCustomerDrawer.vue'
import SelectTrainingCustomerDrawer from '@/views/services/Training/SelectTrainingCustomerDrawer.vue'
import SelectVetCustomerDrawer from '@/views/services/Veterinary/SelectVetCustomerDrawer.vue'
import SelectWalkingCustomerDrawer from '@/views/services/Walking/SelectWalkingCustomerDrawer.vue'

const store = useCalendarStore()

const selectedService = ref(null)

const drawerComponentMap = {
  Boarding: SelectBoarderCustomerDrawer,
  Daycare: SelectDaycareCustomerDrawer,
  Grooming: SelectGroomingCustomerDrawer,
  Training: SelectTrainingCustomerDrawer,
  Veterinary: SelectVetCustomerDrawer,
  Walking: SelectWalkingCustomerDrawer,
}

// Compute the component to render
const currentDrawerComponent = computed(() => {
  return drawerComponentMap[selectedService.value] || null
})

const isAddNewCalendarEventDrawerVisible = ref(true)

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'boarderData',
    'userId',
    'service-selected'
])

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    props.isDrawerOpen=false;
    selectedService.value = null;

   
}

const closeDrawer = () => emit('update:isDrawerOpen', false)

watch(selectedService, val => {
  if (val) {
    emit('service-selected', val)
  }
})

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}
</script>

<template>
    <VNavigationDrawer  :width="325" location="end" class="scrollable-content"
        :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
        <!-- 👉 Title -->
        <AppDrawerHeaderSection title="Select Service" @cancel="closeNavigationDrawer" />

        <PerfectScrollbar :options="{ wheelPropagation: false }">
            <VCard flat>
              <VCol cols="12">
              <VSelect v-model="selectedService" :items="store.availableCalendars" item-title="label" item-value="label"
                label="Select Service" chips clearable />
            </VCol>
            </VCard>
        </PerfectScrollbar>
    </VNavigationDrawer>


    
</template>

<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

.commission-btn {
    margin-left: 735px !important;
    margin-bottom: -17px !important;
}
</style>
