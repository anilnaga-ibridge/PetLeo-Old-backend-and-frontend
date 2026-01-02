<!-- src/components/calendar/EventTooltip.vue -->
<script setup>
import { ref, defineProps, onUnmounted } from 'vue'

const props = defineProps({
  serviceProvider: String,
  petName: String,
  petId: String,
  petType: String,
  gender: String,
  mobile_number: Number,
  petId: String,
  customerName: String,
  serviceType: String,
  bookingStart: String,
  bookingEnd: String,
  visible: Boolean,
  position: Object,
  start: String,
  end: String,
  schedule: String,
})

const petEmojis = ref([
  { title: "Aquatic", key: "🐟" },
  { title: "Bird", key: "🦜" },
  { title: "Cat", key: "🐱" },
  { title: "Chinchillas", key: "🐭" },
  { title: "Dog", key: "🐶" },
  { title: "Ferrets", key: "🐭" },
  { title: "Gerbils", key: "🐁" },
  { title: "Guinea_pig", key: "🦡" },
  { title: "Hamsters", key: "🐹" },
  { title: "Horse", key: "🐴" },
]);

const getPetEmoji = (petType) => {
  const match = petEmojis.value.find(
    (e) => e.title.toLowerCase() === petType?.toLowerCase()
  );
  return match?.key || "";
};
const petEmoji = computed(() => {
  const found = petEmojis.value.find(p => p.title.toLowerCase() === props.petType.toLowerCase())
  return found ? found.key : '🐾' // fallback emoji
})

const tooltipRef = ref(null)
const emit = defineEmits(['tooltip-hover'])
function onTooltipLeave() {
  // Delay the update slightly to allow hover on event again
  setTimeout(() => {
    emit('tooltip-hover', false)
  }, 100)
}
</script>

 <template>
 <VCard
    ref="tooltipRef"
    class="event-tooltip"
    :style="{ top: `${props.position.top}px`, left: `${props.position.left}px` }"
    elevation="6"
   
    @mouseenter="$emit('tooltip-hover', true)"
    @mouseleave="$emit('tooltip-hover', false)"

  >
    <!-- Pet Info -->
    <VRow cols="12">
      <VCol cols="6">
        <strong>{{ props.serviceType }}</strong>
      </VCol>
      <VCol cols="6">
        <strong>{{ petEmoji }} {{ props.petName }}- {{ props.petType }}</strong>
      </VCol>
    </VRow>

    <!-- Customer Info -->
    <VRow cols="12"  class="mt-0" >
      <VCol cols="6">
        📞{{ props.mobile_number }}
      </VCol>
      <VCol cols="6">
         {{ props.gender === 'female' ? '🚺 Female' : '🚹 Male' }}
      </VCol>
    </VRow>

    <VDivider class="my-2" />

    <!-- Vet Info -->
    <!-- <VRow> -->
      <VCol cols="12" style="padding: 5px;">
        👨‍⚕️ <strong>{{ props.serviceProvider }}</strong>
      </VCol>
      <VCol cols="12" style="padding: 5px;">
        <!-- 📅 Saturday at 6:45 AM for 32 mins -->
        📅 On {{ props.start }}, for {{ props.schedule }}
      </VCol>
    <!-- </VRow> -->

    <VDivider class="my-2" />

    <!-- Actions -->
    <VRow justify="space-between" class="mt-1">
      <VCol class="pa-1" cols="4">
        <VBtn variant="outlined" color="error" block size="small">Cancel</VBtn>
      </VCol>
      <VCol class="pa-1" cols="4">
        <VBtn variant="outlined" color="primary" block size="small">View</VBtn>
      </VCol>
      <VCol class="pa-1" cols="4">
        <VBtn variant="outlined" color="success" block size="small">Payment</VBtn>
      </VCol>
    </VRow>
 </VCard>
</template>

<style lang="scss" scoped>
.event-tooltip {
  position: absolute;
  background-color: white;
  border-radius: 10px;
  padding: 16px;
  font-size: 13px;
  color: #333;
  z-index: 9999;
  min-width: 300px;
  max-width: 350px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.2);
}
</style>
