<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewCustomerDialog from '@/views/services/AddNewCustomerDialog.vue'
import AddNewPetDialog from '@/views/services/AddNewPetDialog.vue'
import ShowPetDetaillsDrawer from '@/views/users/ShowPetDetailsDrawer.vue'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const status = ref()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewCustomerDrawerVisible = ref(false)
const isEditCustomerDrawerVisible = ref(false)
const editCustomerData = ref(null)
const isDeleteDialogVisible = ref(false)
const customerIdToDelete = ref(null)
const servicesChoiceData = ref([]);
const categoryChoiceData = ref([]);
const user_data = ref([])
const isAddPetDrawerVisible = ref(false)
const petData = ref()
const customerDataForAddPet = ref()
const route = useRoute()
const isViewPetDetailsDrawerOpen = ref(false);
const petDetailsforProps = ref()

const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

// Headers
const headers = [
    {
        title: 'Name & Email',
        key: 'fullName',
    },
    {
        title: 'Contact Number',
        key: 'contact',
    },
    {
        title: 'Add Pet',
        key: 'pet_count',
    },
    {
        title: 'View Pets',
        key: 'petDetailsView',
    },
    {
        title: 'Created By',
        key: 'user_details'
    },
    {
        title: 'Updated At',
        key: 'updatedAt',
    },
    {
        title: 'Gender',
        key: 'gender',
    },
    {
        title: 'Status',
        key: 'status',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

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
    isSnackbarVisible.value = true;
    snackbarColor.value = 'success';
}

// Get token from storage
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

const fetchCustomersAndPets = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/owners/pets/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );

        if (response.status === 200) {
            console.log('fetchCustomersAndPets-res:', response.data);
            
            users.value = response.data.owners;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;

    try {
        const response = await axios.post(`/api/auth/Customer/switch/`, {
            id: item.id,
            status: item.status
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status === 200) {
            fetchCustomersAndPets();
            handleResponseSuccess(response)
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const addNewUser = async (userData) => {
    userListStore.addUser(userData)
    await fetchCustomersAndPets()
}

const editUser = async (data) => {
    console.log('editUser-data:', data);
    
    editCustomerData.value = data
    isAddNewCustomerDrawerVisible.value = true
    isEditCustomerDrawerVisible.value = true
}

const confirmDelete = (id) => {
    customerIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteGroomingService = async id => {
    if (customerIdToDelete.value) {
        await axios.post(`/api/auth/Customer/delete/`, {
            id: customerIdToDelete.value,

        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        ).then(async r => {
            if (r.status === 204) {
                isDeleteDialogVisible.value = false
                await fetchCustomersAndPets()
                handleResponseSuccess(r)
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewCustomer = () => {
    console.log('in-add new');
    console.log('isAddNewCustomerDrawerVisible', isAddNewCustomerDrawerVisible.value);
    
    
    editCustomerData.value = null;
    isAddNewCustomerDrawerVisible.value = true;
    console.log('isAddNewCustomerDrawerVisible2', isAddNewCustomerDrawerVisible.value);

    isEditCustomerDrawerVisible.value = false;
}

const addPet = (data) => {
    customerDataForAddPet.value = data;
    isAddPetDrawerVisible.value = true
}

const ShowPetDetailsFn = (petData) => {
    petDetailsforProps.value = petData;
    isViewPetDetailsDrawerOpen.value = true
}

watch(isViewPetDetailsDrawerOpen, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchCustomersAndPets();
    }
})
watch(fetchCustomersAndPets)
watch(isAddNewCustomerDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchCustomersAndPets()
    }
})
watch(isAddPetDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchCustomersAndPets();
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchCustomersAndPets();
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Owners and Pets">
                    <VDivider />
                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewCustomer">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>
                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <!-- User -->
                        <template #item.fullName="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="50" :variant="!item.raw.avatar ? 'tonal' : undefined"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg
                                        v-if="item.raw.avatar != '' && item.raw.avatar != null && item.raw.avatar != undefined"
                                        :src="item.raw.avatar" />
                                    <span v-else>{{ avatarText(item.raw.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{
                                            item.raw.fullName
                                            }}</span>
                                    </h6>
                                    <span class="text-sm text-medium-emphasis">@{{ item.raw.email }}</span>
                                </div>
                            </div>
                        </template>

                        <template #item.user_details="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.user_details.fullName }}</span>
                        </template>

                        <template #item.contact="{ item }">
                            <span class="text-capitalize font-weight-medium">+91 {{ item.raw.contact }}</span>
                        </template>

                        <template #item.pet_count="{ item }">
                            <VChip label class="v-chip--size-large v-chip--variant-tonal" color="white"
                                style="padding: 0 6px 0 6px !important; height: 33px !important; background-color: #19235a !important;">
                                <span class="text-capitalize font-weight-medium">
                                    {{ item.raw.pet_count }}
                                </span>
                            </VChip>
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <span style="padding: 0 !important; height: 25px !important;">
                                        <VChip label color="primary" size="large"
                                            style="padding: 0 !important; margin: 0 !important; ">
                                            <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                                color="primary" icon="tabler-square-plus" @click="addPet(item.raw)"
                                                size="large">
                                            </VIcon>
                                        </VChip>
                                    </span>
                                </template>
                                <span>Add Pet</span>
                            </VTooltip>
                        </template>

                        <template #item.petDetailsView="{ item }">
                            <span class="text-capitalize font-weight-medium">
                                <!-- {{ item.raw.petDetailsView?.length }} -->
                            </span>
                            <VTooltip location="top">
                                <template #activator="{ props }">

                                    <VChip class="icon-badge" color="primary" style="margin-left: 20px !important;">
                                        <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                            icon="tabler-eye-filled" @click="ShowPetDetailsFn(item.raw)"
                                            color="primary">

                                        </VIcon>
                                    </VChip>
                                </template>
                                <span>Click to view Pet details</span>
                            </VTooltip>
                        </template>

                        <!-- Updated At -->
                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.gender="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.gender }}</span>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <div>
                                <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)" />
                            </div>
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editUser(item.raw)">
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

                <!-- 👉 Add New User-->

                <AddNewCustomerDialog v-if="isAddNewCustomerDrawerVisible"
                    v-model:isAddUserDrawerOpen="isAddNewCustomerDrawerVisible"
                    :userData="isEditCustomerDrawerVisible ? editCustomerData : null"
                     @facility-data="addNewUser" />


            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this service facility?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteGroomingService">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

        <AddNewPetDialog v-if="isAddPetDrawerVisible" v-model:isNewPetDrawerOpen="isAddPetDrawerVisible"
            :customerData="customerDataForAddPet" :userId="route.query.userId" />
        <!-- 
        <ShowPetDetaillsDrawer v-if="isViewPetDetailsDrawerOpen" v-model:isDrawerOpen="isViewPetDetailsDrawerOpen"
            :petData="petDetailsforProps" :userId="route.query.userId" /> -->

        <ShowPetDetaillsDrawer v-if="isViewPetDetailsDrawerOpen" v-model:isDrawerOpen="isViewPetDetailsDrawerOpen"
            :petData="petDetailsforProps" :userId="route.query.userId" />

        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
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

<style lang="scss">
.app-user-search-filter {
    inline-size: 31.6rem !important;
}

.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}

.fontColor {
    color: black
}
</style>
