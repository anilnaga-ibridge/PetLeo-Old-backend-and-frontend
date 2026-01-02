<script setup>
import {
  requiredValidator
} from '@validators'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'
import { VForm } from 'vuetify/components/VForm'
import { useCalendarStore } from './useCalendarStore'
import appConfig from '@/services/appConfig'

const props = defineProps({
  isDrawerOpen: {
    type: Boolean,
    required: true,
  },
  event: {
    type: null,
    required: true,
  },
  readonly: {
    type: Boolean,
    default: false,
  },
})


const emit = defineEmits([
  'update:isDrawerOpen',
  // 'addEvent',
  'updateEvent',
  'removeEvent',
])

const store = useCalendarStore()
const refForm = ref()

// 👉 Event
const event = ref(JSON.parse(JSON.stringify(props.event)))

const resetEvent = () => {
 event.value = JSON.parse(JSON.stringify(props.event))
  nextTick(() => {
    refForm.value?.resetValidation()
  })
}

watch(() => props.isDrawerOpen, resetEvent)

const removeEvent = () => {
  emit('removeEvent', event.value.id)

  // Close drawer
  emit('update:isDrawerOpen', false)
}

const handleSubmit = () => {
  refForm.value?.validate().then(({ valid }) => {

    if (valid) {
      // If id exist on id => Update event
      if ('id' in event.value)
        emit('updateEvent', event.value)

      // Else => add new event
      // else
      //   emit('addEvent', event.value)

      // Close drawer
      emit('update:isDrawerOpen', false)
    }
  })
}


// 👉 Form
const onCancel = () => {

  // Close drawer
  emit('update:isDrawerOpen', false)
  nextTick(() => {
    refForm.value?.reset()
    resetEvent()
    refForm.value?.resetValidation()
  })
}

const startDateTimePickerConfig = computed(() => {
  const config = {
    enableTime: !event.value.allDay,
    dateFormat: `Y-m-d${event.value.allDay ? '' : ' H:i'}`,
  }

  if (event.value.end)
    config.maxDate = event.value.end
  return config
})

const endDateTimePickerConfig = computed(() => {
  const config = {
    enableTime: !event.value.allDay,
    dateFormat: `Y-m-d${event.value.allDay ? '' : ' H:i'}`,
  }

  if (event.value.start)
    config.minDate = event.value.start

  return config
})

const dialogModelValueUpdate = val => {
  emit('update:isDrawerOpen', val)
}

const fetchAvailableCalendars = () => {
  if (appConfig.FINALLIST_SERVICES.length > 0) {

    // Assuming response.data is an array of service objects with 'serviceName' field
    const services = appConfig.FINALLIST_SERVICES;

    // Map services to calendar format
    store.availableCalendars = services
      .filter(service => service && service.title) // only include services with title
      .map(service => ({
        label: service.title,
        color: getRandomColor(),
      }));

    // Set all services as selected by default
    store.selectedCalendars = store.availableCalendars.map(cal => cal.label)
  }
};

// Random color assigner (basic demo)
const getRandomColor = () => {
  const colors = ['primary', 'secondary', 'success', 'info', 'warning', 'error']
  return colors[Math.floor(Math.random() * colors.length)]
};

fetchAvailableCalendars()

const isEditMode = computed(() => 'id' in event.value)
const isReadonly = computed(() => props.readonly && isEditMode.value)
</script>

<template>
  <VNavigationDrawer temporary location="end" v-if="props.event.id != null" :model-value="props.isDrawerOpen" width="420" class="scrollable-content"
    @update:model-value="dialogModelValueUpdate">
    <!-- 👉 Header -->
    <AppDrawerHeaderSection :title="'Event s'" @cancel="$emit('update:isDrawerOpen', false)">
      <template #beforeClose>
        <IconBtn v-show="event.id" @click="removeEvent">
          <VIcon size="18" icon="tabler-trash" />
        </IconBtn>
      </template>
    </AppDrawerHeaderSection>
    <PerfectScrollbar :options="{ wheelPropagation: false }">
      <VCard flat>
        <VCardText>
          <!-- SECTION Form -->
          <VForm ref="refForm" @submit.prevent="handleSubmit">
            <!-- <h6>{{ event }}</h6> -->

            <VRow>
              <!-- 👉 Title -->
              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppTextField v-model="event.customerDetail.fullName" label="Owner" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppTextField v-model="event.customerDetail.email" label="Email" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppTextField v-model="event.customerDetail.contact" label="Mobile" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppTextField v-model="event.petDetail.petName" label="Pet Name" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <VCol cols="6" class="text-capitalize font-weight-medium" v-if="event.petDetail?.breed_details">
                <AppTextField v-model="event.petDetail.breed_details.petType.name" label="Breed"
                  :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <!-- Breed Field -->
              <VCol cols="6" class="text-capitalize font-weight-medium" v-if="event.petDetail?.breed_details">
                <AppTextField v-model="event.petDetail.breed_details.breed" label="Breed"
                  :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <!-- Age Field -->
              <VCol cols="6" class="text-capitalize font-weight-medium" v-if="event.petDetail">
                <AppTextField v-model="event.petDetail.age" label="Age" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

                <VCol cols="6" class="text-capitalize font-weight-medium" v-if="event.petDetail">
                <AppTextField v-model="event.petDetail.gender" label="Gender" :rules="[requiredValidator]" :readonly="isReadonly"/>
              </VCol>

              <!-- 👉 Start date -->
              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppDateTimePicker :key="JSON.stringify(startDateTimePickerConfig)" v-model="event.booking_start"
                  :rules="[requiredValidator]" label="Start date" :config="startDateTimePickerConfig" :readonly="isReadonly"/>
              </VCol>

              <!-- 👉 End date -->
              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppDateTimePicker :key="JSON.stringify(endDateTimePickerConfig)" v-model="event.booking_end"
                  :rules="[requiredValidator]" label="End date" :config="endDateTimePickerConfig" :readonly="isReadonly"/>
              </VCol>

              <!-- 👉 All day -->
              <!-- <VCol cols="12">
                <VSwitch
                  v-model="event.allDay"
                  label="All day"
                />
              </VCol> -->

              <!-- 👉 Event URL -->
              <VCol cols="12" class="text-capitalize font-weight-medium">
                <AppTextField v-model="event.serviceProvider_detail.fullName" label="Service-provider" :readonly="isReadonly"/>
              </VCol>

              <VCol cols="12" class="text-capitalize font-weight-medium" v-if="event.status">
                <span>Status: </span>
                <!-- <AppTextField v-model="event.paymentStatus" label="Payment Status" :readonly="isReadonly"/> -->
                <VChip v-model="event.status" label="Payment Status" :readonly="isReadonly" :color="event.paymentStatus === 'pending' ? 'warning' : 'success'">
                  {{ event.status }}
                </VChip>
              </VCol>

              <VCol cols="12" v-if="event.paymentStatus">
                <span class="text-capitalize font-weight-medium">Payment Status: </span>
                <!-- <AppTextField v-model="event.paymentStatus" label="Payment Status" :readonly="isReadonly"/> -->
                <VChip v-model="event.paymentStatus" label="Payment Status" :readonly="isReadonly" :color="event.paymentStatus === 'pending' ? 'warning' : 'success'">
                  {{ event.paymentStatus }}
                </VChip>
              </VCol>

              <VCol cols="12" v-if="event.price">
                <span class="text-capitalize font-weight-medium">Amount: </span>
                <!-- <AppTextField v-model="event.paymentStatus" label="Payment Status" :readonly="isReadonly"/> -->
                <VChip v-model="event.price" label="Payment Status" :readonly="isReadonly" color="primary">
                  {{ event.price }}
                </VChip>
              </VCol>

              <!-- 👉 Form buttons -->
              <!-- <VCol cols="12">
                <VBtn type="submit" class="me-3">
                  Submit
                </VBtn>
                <VBtn variant="tonal" color="secondary" @click="onCancel">
                  Cancel
                </VBtn>
              </VCol> -->
            </VRow>
          </VForm>
          <!-- !SECTION -->
        </VCardText>
      </VCard>
    </PerfectScrollbar>
  </VNavigationDrawer>

</template>
