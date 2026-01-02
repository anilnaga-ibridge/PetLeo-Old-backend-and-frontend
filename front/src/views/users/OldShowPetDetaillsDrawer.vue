<script setup>
import { ref } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userId: {
        type: String,
        required: true
    },
    petData: {
        type: Object,
        required: true
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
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
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}


const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}


const extractedPetData = ref([])

if (props.petData) {
    extractedPetData.value = props.petData.pets;

}

</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="700" location="end" class="scrollable-content"
            :class="customers != null || customers != undefined ? 'selectedCustomer' : 'selectCustomer'"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->

            <AppDrawerHeaderSection title="Basic Obedience Training's Duration list" @cancel="closeNavigationDrawer" />
            <VDivider />
            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText style="padding: 0;margin-bottom: 5px;">

                        <!-- <h1>{{ extractedPetData }}</h1> -->
                        <VRow class="mainCard">
                            <h3>Pet Name</h3>
                            <h3>Pet Type</h3>
                            <h3>Age</h3>
                            <h3>Gender</h3>
                        </VRow>

                    </VCardText>

                    <VRow v-if="extractedPetData.length !== 0" v-for="(item, index) in extractedPetData" :key="index"
                        class="mainCard">
                        <span>{{ item.petName }}</span>
                        <span>{{ item.petType }}</span>
                        <span>{{ item.age }}</span>
                        <span>{{ item.gender }}</span>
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
                <VBtn style="background-color: aliceblue;" color="primary" @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>

</template>


<style lang="css">
.mainCard {
    margin: 12px !important;
    display: flex;
    justify-content: space-between;
}

.styleBtns {
    margin-left: -26px
}

.removePaddingchips {
    padding: 0;
}

.selectCustomer {
    width: 35% !important;
}

.selectedCustomer {
    width: 25% !important;

}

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