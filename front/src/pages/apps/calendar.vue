<script setup>
import FullCalendar from '@fullcalendar/vue3'
import {
  blankEvent,
  useCalendar,
} from '@/views/apps/calendar/useCalendar'
import { useCalendarStore } from '@/views/apps/calendar/useCalendarStore'
import { useResponsiveLeftSidebar } from '@core/composable/useResponsiveSidebar'
import EventTooltip from '@/views/apps/calendar/EventTooltip.vue'
import dayjs from 'dayjs'
import { hasPermission } from '@/apiServices/assignRolesAndPermissions'

// Components
import CalendarEventHandler from '@/views/apps/calendar/CalendarEventHandler.vue'
import { convertToReadableDate, calculateDuration } from '@/dateTimeHelpers'
import SelectBoarderCustomerDrawer from '@/views/services/Boarding/selectBoarderCustomerDrawer.vue'
import SelectDaycareCustomerDrawer from '@/views/services/Daycare/SelectDaycareCustomerDrawer.vue'
import SelectGroomingCustomerDrawer from '@/views/services/Grooming/SelectGroomingCustomerDrawer.vue'
import SelectTrainingCustomerDrawer from '@/views/services/Training/SelectTrainingCustomerDrawer.vue'
import SelectVetCustomerDrawer from '@/views/services/Veterinary/SelectVetCustomerDrawer.vue'
import SelectWalkingCustomerDrawer from '@/views/services/Walking/SelectWalkingCustomerDrawer.vue'
import SelectService from './SelectService.vue'

const canCreate = hasPermission('create');
const canEdit = hasPermission('edit');
const canDelete = hasPermission('delete');
const canViewOnly = hasPermission('viewOnly');
const canViewGlobally = hasPermission('viewGlobally');

const store = useCalendarStore()

// // Selected service type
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

const isAddNewCalendarEventDrawerVisible = ref(false)
const selectServiceDrawer = ref(false);
const addNewCalendarEvent = () => {
  selectServiceDrawer.value = true;
  isAddNewCalendarEventDrawerVisible.value = false;
}
// 👉 Event
const event = ref(structuredClone(blankEvent))

const isEventHandlerSidebarActive = ref(false)
watch(isEventHandlerSidebarActive, val => {
  if (!val)
    event.value = structuredClone(blankEvent)
})

const tooltipHideTimer = ref(null)
const isHoveringEventOrTooltip = ref(false)

const showTooltip = ref(false)

const tooltipData = ref({
  petName: '',
  petType: '',
  petId: '',
  customerName: '',
  serviceType: '',
  bookingStart: '',
  bookingEnd: '',
  position: { top: 0, left: 0 },
  mobile_number: null,
  gender: '',
  serviceProvider: '',
  start: '',
  end: '',
  schedule: '',

})

const { isLeftSidebarOpen } = useResponsiveLeftSidebar()
const { refCalendar, calendarOptions, updateEvent, removeEvent, jumpToDate } = useCalendar(event, isEventHandlerSidebarActive, isLeftSidebarOpen)

// 👉 Check all
const checkAll = computed({
  get: () => store.selectedCalendars.length === store.availableCalendars.length,
  set: val => {
    if (val)
      store.selectedCalendars = store.availableCalendars.map(i => i.label)
    else if (store.selectedCalendars.length === store.availableCalendars.length)
      store.selectedCalendars = []
  },
})

calendarOptions.eventDidMount = (info) => {
  const el = info.el
  el.addEventListener('mouseenter', () => handleEventHover(true))
  el.addEventListener('mouseleave', () => handleEventHover(false))
}


calendarOptions.eventMouseEnter = (info) => {
  const el = info.el
  const event = info.event

  if (!el) return

  const rect = el.getBoundingClientRect()

  const bookingEndConvert = event.extendedProps.booking_start

  tooltipData.value = {
    petName: event.extendedProps.petDetail?.petName || '',
    petId: event.extendedProps.petDetail?.id || '',
    petType: event.extendedProps.petDetail?.breed_details.petType.name || '',
    customerName: event.extendedProps.customerDetail?.fullName || 'Unknown Customer',
    mobile_number: event.extendedProps.customerDetail?.contact || 'Unknown Contact',
    pet_gender: event.extendedProps.petDetail?.gender || '',
    serviceProvider: event.extendedProps.serviceProvider_detail?.fullName || 'Unknown Service Provider',
    bookingStart: convertToReadableTime(event.extendedProps.booking_start),
    bookingEnd: convertToReadableTime(event.extendedProps.booking_end),
    schedule: calculateDuration(event.extendedProps.booking_start, event.extendedProps.booking_end),
    start: convertToReadableDate(event.extendedProps.booking_start),
    end: convertToReadableDate(event.extendedProps.booking_end),
    serviceType: event.extendedProps.service,
    position: {
      top: rect.top + rect.height + window.scrollY,
      left: rect.left + window.scrollX,
    },
  }

  isHoveringEventOrTooltip.value = true
  showTooltip.value = true
}

calendarOptions.eventMouseLeave = () => {
  // Delay checking to see if tooltip is still hovered
  setTimeout(() => {
    if (!isHoveringEventOrTooltip.value) {
      showTooltip.value = false
    } else if (showTooltip.value != true && isHoveringEventOrTooltip.value == true) {
      showTooltip.value = false
    }
  }, 100)
}

const convertToReadableTime = (date) => {
  return dayjs(date).format('h:mm A')
}

const isHoveringEvent = ref(false)
const isHoveringTooltip = ref(false)
let hideTimeout = null

function handleEventHover(isHovering) {
  isHoveringEvent.value = isHovering
  updateTooltipVisibility()
}

function handleTooltipHover(isHovering) {
  isHoveringTooltip.value = isHovering
  updateTooltipVisibility()
}

function updateTooltipVisibility() {
  clearTimeout(hideTimeout)
  if (!isHoveringEvent.value && !isHoveringTooltip.value) {
    hideTimeout = setTimeout(() => {
      showTooltip.value = false
    }, 100)
  }
}
const handleServiceSelected = service => {
  console.log('service',service)
  selectedService.value = service
  isAddNewCalendarEventDrawerVisible.value = true
}
// ✅ Watchers to reset state
watch(selectedService, newVal => {
  if (!newVal) selectedService.value = null
})
</script>

<template>
  <div>
    <VCard>
      <!-- `z-index: 0` Allows overlapping vertical nav on calendar -->
      <VLayout style="z-index: 0;">
        <!-- 👉 Navigation drawer -->
        <VNavigationDrawer v-model="isLeftSidebarOpen"  @update:model-value="val => $emit('update:isDrawerOpen', val)" width="292" absolute touchless location="start"
          class="calendar-add-event-drawer" :temporary="$vuetify.display.mdAndDown">
          <div style="margin: 1.4rem;">
            <!-- <VBtn block prepend-icon="tabler-plus" @click="isEventHandlerSidebarActive = true">
              Add event
            </VBtn> -->
            <VRow>
              <!-- <VCol cols="12">
                <VSelect v-model="selectedService" :items="store.availableCalendars" item-title="label"
                  item-value="label" label="Select Service" chips clearable />
              </VCol> -->

              <VCol cols="12">
                <VTooltip location="top">
                  <template #activator="{ props }">
                    <VBtn block prepend-icon="tabler-plus" v-bind="props" @click="addNewCalendarEvent" :disabled="!canCreate">
                      Add event
                    </VBtn>
                  </template>
                  <span>Select service first.</span>
                </VTooltip>
              </VCol>

            </VRow>


          </div>

          <VDivider />

          <!-- <div class="d-flex align-center justify-center pa-2 mb-3">
            <AppDateTimePicker :model-value="new Date().toJSON().slice(0, 10)" :config="{ inline: true }"
              class="calendar-date-picker" @input="jumpToDate($event.target.value)" />
          </div> -->

          <VDivider />
          <div class="pa-7">
            <p v-if="store.availableCalendars.length != 1" class="text-sm text-uppercase text-disabled mb-3">
              FILTER
            </p>

            <div v-if="store.availableCalendars.length != 1" class="d-flex flex-column calendars-checkbox">
              <VCheckbox v-model="checkAll" label="View all" />
              <VCheckbox v-for="calendar in store.availableCalendars" :key="calendar.label"
                v-model="store.selectedCalendars" :value="calendar.label" :color="calendar.color"
                :label="calendar.label" />
            </div>
          </div>
        </VNavigationDrawer>

        <VMain>
          <VCard flat>
            <FullCalendar ref="refCalendar" :options="calendarOptions" />
          </VCard>
        </VMain>
      </VLayout>
    </VCard>

    <EventTooltip v-if="showTooltip" :service-provider="tooltipData.serviceProvider" :pet-name="tooltipData.petName"
      :pet-id="tooltipData.petId" :pet-type="tooltipData.petType" :customer-name="tooltipData.customerName"
      :mobile_number="tooltipData.mobile_number" :gender="tooltipData.pet_gender"
      :service-type="tooltipData.serviceType" :booking-start="tooltipData.bookingStart"
      :booking-end="tooltipData.bookingEnd" :start="tooltipData.start" :end="tooltipData.end"
      :schedule="tooltipData.schedule" :position="tooltipData.position" @tooltip-hover="handleTooltipHover" />

    <CalendarEventHandler v-model:isDrawerOpen="isEventHandlerSidebarActive" :event="event" @update-event="updateEvent"
      @remove-event="removeEvent" :readonly="!!event.id" />

    <SelectService v-model:isDrawerOpen="selectServiceDrawer" @service-selected="handleServiceSelected"/>

    <!-- Dynamic Drawer -->
    <component :is="currentDrawerComponent" v-if="isAddNewCalendarEventDrawerVisible && currentDrawerComponent"
      v-model:isDrawerOpen="isAddNewCalendarEventDrawerVisible" />

   
  </div>
</template>

<style lang="scss">
@use "@core/scss/template/libs/full-calendar";

.calendars-checkbox {
  .v-label {
    color: rgba(var(--v-theme-on-surface), var(--v-high-emphasis-opacity));
    opacity: var(--v-high-emphasis-opacity);
  }
}

.calendar-add-event-drawer {
  &.v-navigation-drawer:not(.v-navigation-drawer--temporary) {
    border-end-start-radius: 0.375rem;
    border-start-start-radius: 0.375rem;
  }
}

.calendar-date-picker {
  display: none;

  +.flatpickr-input {
    +.flatpickr-calendar.inline {
      border: none;
      box-shadow: none;

      .flatpickr-months {
        border-block-end: none;
      }
    }
  }

  &~.flatpickr-calendar .flatpickr-weekdays {
    margin-block: 0 4px;
  }
}
</style>

<style lang="scss" scoped>
.v-layout {
  overflow: visible !important;

  .v-card {
    overflow: visible;
  }
}
</style>
