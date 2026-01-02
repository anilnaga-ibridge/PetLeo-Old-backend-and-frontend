<script setup>
import { avatarText } from '@/@core/utils/formatters';
import { paginationMeta } from '@/@fake-db/utils';
import { convertToReadableDate } from '@/dateTimeHelpers';
import AddNewPetDrawer from '@/views/services/AddNewPetDrawer.vue';
import axios from '@axios';
import { ref } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';
import { VDataTableServer } from 'vuetify/labs/VDataTable';
import AddNewPetDialog from '../services/AddNewPetDialog.vue';

const route = useRoute()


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


const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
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
const isAddPetDrawerVisible = ref(false)
const customerDataForAddPet = ref()

const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
    // Extract the success message from the response if available
    const successMessage = response.data?.message || 'Operation completed successfully.';

    // Update the snackbar message with the success message
    snacMsg.value = successMessage;
    isSnackbarVisible.value = true;  // Show the snackbar
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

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

const users = ref([])
if (props.petData) {
    users.value = props.petData.pets;
}

const headers = [
    {
        title: 'Pet Name',
        key: 'petName',
    },
    {
        title: 'Pet Type',
        key: 'pets',
    },
    {
        title: 'Gender',
        key: 'gender',
    },
    {
        title: 'Age',
        key: 'age',
    },
    {
        title: 'Date of Birth',
        key: 'dateOfBirth',
    },
    // {
    //     title: 'Created At',
    //     key: 'createdAt',
    // },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

const ownerIdToDelete = ref()
const petIdToDelete = ref()
const isDeleteDialogVisible = ref(false)

const confirmDelete = (data) => {
    ownerIdToDelete.value = data.owner
    petIdToDelete.value = data.id
    isDeleteDialogVisible.value = true
}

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

const deletePet = async id => {
    if (ownerIdToDelete.value) {
        await axios.post(`/api/auth/Customer/Pet/delete/?petId=${petIdToDelete.value}&ownerId=${ownerIdToDelete.value}`, 
        {},
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    ).then(async r => {
            if (r.status === 204) {
                isDeleteDialogVisible.value = false
                users.value = props.petData.pets;
                // await fetchCustomersAndPets()
                handleResponseSuccess(r)
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const editPet = (data) => {
    data = props.petData
    customerDataForAddPet.value = data
    isAddPetDrawerVisible.value = true
}

watch(isAddPetDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        // fetchCustomersAndPets();
    }
})
</script>

<template>
    <section>
        <VNavigationDrawer persistent :max-width="800" location="end" class="scrollable-content"
            :class="customers != null || customers != undefined ? 'selectedCustomer' : 'selectCustomer'"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->

            <AppDrawerHeaderSection title="Pet List" @cancel="closeNavigationDrawer" />
            <VDivider />
            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VRow>
                    <VCol cols="12">
                        <VCard>
                            <VCardText class="d-flex flex-wrap py-4 gap-4">
                                <div class="me-3 d-flex gap-3">
                                    <AppSelect :model-value="options.itemsPerPage" :items="[
                                        { value: 10, title: '10' },
                                        { value: 25, title: '25' },
                                        { value: 50, title: '50' },
                                        { value: 100, title: '100' },
                                        { value: -1, title: 'All' },
                                    ]" style="width: 6.25rem;"
                                        @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                                </div>
                                <VSpacer />

                            </VCardText>
                            <VDivider />

                            <!-- SECTION datatable -->
                            <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                                :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                                @update:options="options = $event">

                                <!-- User -->
                                <template #item.petName="{ item }">
                                    <div class="d-flex align-center">
                                        <VAvatar size="50" :variant="!item.raw.avatar ? 'tonal' : undefined"
                                            :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                            <VImg
                                                v-if="item.raw.avatar != '' && item.raw.avatar != null && item.raw.avatar != undefined"
                                                :src="item.raw.avatar" />
                                            <span v-else>{{ avatarText(item.raw.petName) }}</span>
                                        </VAvatar>

                                        <div class="d-flex flex-column">
                                            <h6 class="text-base">
                                                <span class="text-capitalize font-weight-medium fontColor">{{
                                                    item.raw.petName
                                                    }}</span>
                                            </h6>
                                        </div>
                                    </div>
                                </template>

                                <template #item.pets="{ item }">
                                    <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{
                                            item.raw.breed_details.petType.name
                                        }}</span>
                                    </h6>
                                    <span class="text-sm text-medium-emphasis">{{ item.raw.breed_details.breed }}</span>
                                </div>
                                </template>

                                <!-- Pet Gender -->
                                <template #item.gender="{ item }">
                                    <span class="text-capitalize font-weight-medium">{{ item.raw.gender }}</span>
                                </template>

                                <template #item.age="{ item }">
                                    <span class="text-capitalize font-weight-medium"> 
                                        {{ item.raw.age }} {{ item.raw.age == 1 ? 'year' : 'years' }}
                                    </span>
                                </template>


                                <!-- <template #item.createdAt="{ item }">
                                    <span class="text-capitalize font-weight-medium">{{
                                        convertToReadableDate(item.raw.createdAt) }}</span>
                                </template> -->

                                <template #item.status="{ item }">
                                    <div>
                                        <VSwitch v-model="item.raw.status"
                                            @update:model-value="switchStatus(item.raw)" />
                                    </div>
                                </template>

                                <!-- Delete -->
                                <template #item.actions="{ item }">
                                    <IconBtn @click="confirmDelete(item.raw)">
                                        <VIcon color="error" icon="tabler-trash" />
                                    </IconBtn>

                                    <IconBtn @click="editPet(item.raw)">
                                        <VIcon color="primary" icon="tabler-edit" />
                                    </IconBtn>

                                </template>

                                <!-- pagination -->
                                <template #bottom>
                                    <VDivider />
                                    <div
                                        class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                        <p class="text-sm text-disabled mb-0">
                                            {{ paginationMeta(options, totalUsers) }}
                                        </p>

                                        <VPagination v-model="options.page"
                                            :length="Math.ceil(totalUsers / options.itemsPerPage)"
                                            :total-visible="$vuetify.display.xs ? 1 : Math.ceil(totalUsers / options.itemsPerPage)">
                                            <template #prev="slotProps">
                                                <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                                    Previous
                                                </VBtn>
                                            </template>

                                            <template #next="slotProps">
                                                <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                                    Next
                                                </VBtn>
                                            </template>
                                        </VPagination>
                                    </div>
                                </template>
                            </VDataTableServer>
                            <!-- SECTION -->
                        </VCard>

                    </VCol>
                </VRow>
            </PerfectScrollbar>
        </VNavigationDrawer>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this service facility?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deletePet">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

    </section>
    <!-- <AddNewPetDrawer v-if="isAddNewPetDrawerVisible && thisDataForAddPetForCustomer_data !== ''"
        v-model:isNewPetDrawerOpen="isAddNewPetDrawerVisible" :customerData="thisDataForAddPetForCustomer_data" /> -->

        <AddNewPetDialog v-if="isAddPetDrawerVisible" v-model:isNewPetDrawerOpen="isAddPetDrawerVisible"
        :customerData="customerDataForAddPet" :userId="route.query.userId" />
</template>

<style lang="scss"></style>