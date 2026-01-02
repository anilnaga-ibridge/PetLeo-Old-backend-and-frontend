<script setup>
import { ref } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    serviceisDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userId: {
        type: String,
        required: true
    },
    serviceDurationData: {
        type: Object,
        required: true
    }
})

const emit = defineEmits([
    'update:serviceisDrawerOpen',
    'trainingFacilityData',
    'userId',
    'services'
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const refForm = ref()
const customers = ref('')


// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:serviceisDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}


const handleDrawerModelValueUpdate = val => {

    emit('update:serviceisDrawerOpen', val)
}


const durationsData = ref([])

if (props.serviceDurationData) {
    durationsData.value = props.serviceDurationData.serviceDuration;
}

</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="500" location="end" class="scrollable-content"
            :class="customers != null || customers != undefined ? 'selectedCustomer' : 'selectCustomer'"
            :model-value="props.serviceisDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->

            <AppDrawerHeaderSection title="Basic Obedience Training's Duration list" @cancel="closeNavigationDrawer" />
            <VDivider />
            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText style="padding: 0 !important; margin-bottom: 5px !important;">

                        <!-- <h1>{{ durationsData }}</h1> -->
                        <VRow class="mainCard">
                            <h3>Duration</h3>
                            <h3>Amount</h3>
                        </VRow>

                    </VCardText>

                    <VRow v-if="durationsData.length !== 0" v-for="(item, index) in durationsData" :key="index"
                        class="mainCard">
                        <span>{{ item.hours }} hrs &nbsp;&nbsp;{{ item.minutes }} mins</span>
                        <span>₹&nbsp;{{ item.price }}</span>
                    </VRow>
                </VCard>
            </PerfectScrollbar>
        </VNavigationDrawer>
        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div>
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>
</template>

<style lang="css">
.mainCard {
    margin: 0px !important;
    display: flex !important;
    justify-content: space-around !important;
}

.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

/* .selectCustomer {
    width: 35% !important;
} */

/* .selectedCustomer {
    width: 25% !important;

} */

.totalAmount {
    height: 40px;
    background-color: rgb(170, 168, 168);
    justify-content: center;
    display: flex;
    align-items: center;
}

.marginStyle {
    margin: 25px;
    line-height: 90px;
    color: #7367f0;
    cursor: pointer;
}
</style>