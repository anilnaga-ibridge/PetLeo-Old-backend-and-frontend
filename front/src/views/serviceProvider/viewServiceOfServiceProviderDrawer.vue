<script setup>
import { ref } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    services_details: {
        required: true,
        type: [],
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'services_details',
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


const choosenServicesData = ref([])

if (props.services_details && props.services_details.length) {
    // data.userData.push(...data.allUsersWithRoleData);
    choosenServicesData.value = props.services_details;
}

</script>

<template>
    <section>
        <VNavigationDrawer temporary :width="700" location="end" class="scrollable-content"
            :class="customers != null || customers != undefined ? 'selectedCustomer' : 'selectCustomer'"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->

            <AppDrawerHeaderSection title="Choosen Services" @cancel="closeNavigationDrawer" />
            <VDivider />
            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <div class="bg-white rounded-lg shadow-sm overflow-hidden">
                    <!-- <div class="px-6 py-4 flex justify-between items-center border-b border-gray-200"> -->
                    <!-- <h2 class="text-xl font-semibold text-gray-800">Chosen Services</h2> -->
                    <button @click="closeDrawer" class="text-gray-500 hover:text-gray-700">
                        <XIcon class="h-5 w-5" />
                    </button>
                    <!-- </div> -->
                    <div class="overflow-x-auto" style="padding-left: 75px !important;">
                        <table class="min-w-full">
                            <thead>
                                <tr>
                                    <th
                                        class="text-left text-md font-medium text-gray-500 uppercase tracking-wider py-3 px-4">
                                        Service ID
                                    </th>
                                    <th
                                        class="text-left text-md font-medium text-gray-500 uppercase tracking-wider py-3 px-4">
                                        Service Name
                                    </th>
                                </tr>
                            </thead>
                            <tbody class="bg-white">
                                <tr v-for="service in services_details" :key="service.id" class="hover:bg-gray-50">
                                    <td class="text-md text-gray-900 py-4 px-4">#{{ service.id }}</td>
                                    <td class="text-md text-gray-900 py-4 px-4">{{ service.display }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>


                <!-- <VCard flat>
                <VCardText style="margin-bottom: 5px;">
                    <VRow class="mainCard">
                        <h1>Service ID</h1>
                        <h1>Service Name</h1>
                    </VRow>
                </VCardText>

                <VRow class="mainCard" v-for="service in choosenServicesData" :key="service.id">
                    <span>#{{ service.id }}</span>
                    <span>{{ service.display }}</span>
                </VRow>
            </VCard> -->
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