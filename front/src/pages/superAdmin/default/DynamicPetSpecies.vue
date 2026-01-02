<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { convertToReadableDate } from '@/dateTimeHelpers'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import AddBreedsForPetTypeDialog from './AddBreedsForPetTypeDialog.vue'
import ViewPetBreedsDrawer from './viewPetBreedsDrawer.vue'
import AddNewPetTypeDrawer from '@/views/superAdmin/default/AddNewPetTypeDrawer.vue'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const editPetTypeData = ref(null)
const isDeleteDialogVisible = ref(false)
const petTypeIdToDelete = ref(null)

const isAddPetBreedDialog = ref(false)
const isViewPetDetailsDrawerOpen = ref(false);
const isAddNewPetTypeDrawerVisible = ref(false)

const petTypeBreeds = ref()
const petType = ref()
const route = useRoute()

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
        title: 'Pet Type',
        key: 'name',
    },
    {
        title: 'Add Breed',
        key: 'breeds',
    },
    {
        title: 'View Breeds',
        key: 'petDetailsView',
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

const fetchAllDynamicPetSpecies = async () => {
    try {
        const response = await axios.post(`/api/auth/dynamic-pet/type/fetchAll/`, {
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
            users.value = response.data.results;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const editPetType = async (data) => {
    editPetTypeData.value = data
    isAddPetBreedDialog.value = true;
    // isAddNewPetTypeDrawerVisible.value=true; 
}

const confirmDelete = (id) => {
    petTypeIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deletePetType = async id => {
    if (petTypeIdToDelete.value) {
        await axios.post(`/api/auth/dynamic-pet/type/delete/`, {
            id: petTypeIdToDelete.value,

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
                await fetchAllDynamicPetSpecies()
                handleResponseSuccess(r)
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addPetBreed = (data) => {
    editPetTypeData.value = null;
    petType.value = data;
    isAddPetBreedDialog.value = true
}

const addNewPetType = (data) => {
    editPetTypeData.value = null;
    isAddNewPetTypeDrawerVisible.value = true;

}

const viewBreeds = (data) => {
    petTypeBreeds.value = data;
    editPetTypeData.value = null
    isViewPetDetailsDrawerOpen.value = true;
}
watch(fetchAllDynamicPetSpecies())
watch(isViewPetDetailsDrawerOpen, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllDynamicPetSpecies();
    }
})

watch(isAddNewPetTypeDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchAllDynamicPetSpecies()
    }
})

watch(isAddPetBreedDialog, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllDynamicPetSpecies();
    }
})
watch([selectedPlan, searchQuery, selectedRole, selectedStatus, options], () => {
    fetchAllDynamicPetSpecies()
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewPetType">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>
                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <template #item.breeds="{ item }">
                            <VChip label class="v-chip--size-large v-chip--variant-tonal" color="white"
                                style="padding: 0 6px 0 6px !important; height: 33px !important; background-color: #19235a !important;">
                                <span class="text-capitalize font-weight-medium">
                                    {{ item.raw.breeds.length }}
                                </span>
                            </VChip>
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <span style="padding: 0 !important; height: 25px !important;">
                                        <VChip label color="primary" size="large"
                                            style="padding: 0 !important; margin: 0 !important; ">
                                            <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                                color="primary" icon="tabler-square-plus" @click="addPetBreed(item.raw)"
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
                                            icon="tabler-eye-filled" @click="viewBreeds(item.raw)" color="primary">

                                        </VIcon>
                                    </VChip>
                                </template>
                                <span>Click to view Breeds</span>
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

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editPetType(item.raw)">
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

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this service facility?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deletePetType">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

        <AddBreedsForPetTypeDialog v-if="isAddPetBreedDialog" v-model:isNewPetDrawerOpen="isAddPetBreedDialog"
            :pet-type-data="petType" :editTypeData="editPetTypeData ? editPetTypeData : null" />

        <AddNewPetTypeDrawer v-if="isAddNewPetTypeDrawerVisible" v-model:isDrawerOpen="isAddNewPetTypeDrawerVisible"
            :petTypeData="editPetTypeData" />

        <ViewPetBreedsDrawer v-if="isViewPetDetailsDrawerOpen" v-model:isDrawerOpen="isViewPetDetailsDrawerOpen"
            :petTypeData="petTypeBreeds" :userId="route.query.userId" />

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

<style lang="scss" scoped>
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
