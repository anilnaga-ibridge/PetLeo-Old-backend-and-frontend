<script setup>
import { requiredValidator } from '@/@core/utils/validators'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
// import AddNewCategoryForServicesDrawer from '@/views/services/AddNewCategoryForServicesDrawer.vue'
import AddNewVetCategoryDrawer from '@/views/services/Veterinary/AddNewVetCategoryDrawer.vue'
import { avatarText } from '@core/utils/formatters'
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
const route = useRoute()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewVeterinaryCategoryDrawerVisible = ref(false)
const isDeleteDialogVisible = ref(false)
const categoryIdToDelete = ref(null)
const isAddNewCategoryDrawerVisible = ref(false)
const isEditCategoryDrawerVisible = ref(false)
const servicesChoiceDataForAddCategory = ref([])
const editCategoryDetailData = ref()

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create')
const canEdit = hasPermission('edit');
const canDelete = hasPermission('delete');
const canViewOnly = hasPermission('viewOnly');
const canViewGlobally = hasPermission('viewGlobally');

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
        title: 'Image',
        key: 'categoryImage',
    },
    {
        title: 'Name',
        key: 'categoryData',
    },
    {
        title: 'Updated At',
        key: 'updatedAt',
    },
    {
        title: 'Created At',
        key: 'createdAt',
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
    isSnackbarVisible.value = true;  // Show the snackbar
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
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

const fetchAllVetCategories = async () => {
    try {
        let data = {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        }
        const response = await axios.post(`/api/auth/Service/Veterinary/Category/fetchAll/`, data,
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status == 200 ?? response.status == 204) {

            users.value = response.data.categories;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/Category/switch/?id=${item.id}`, {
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
            handleResponseSuccess(response)
            fetchAllVetCategories();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const addNewUser = async vetCategoryData => {
    userListStore.addUser(vetCategoryData)
    // refetch User
    await fetchAllVetCategories()
}

const confirmDelete = (id) => {
    categoryIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteCategories = async id => {
    if (categoryIdToDelete.value) {
        await axios.post(`/api/auth/Service/Veterinary/Category/delete/?id=${categoryIdToDelete.value}`, {
            // subcategoryId: categoryIdToDelete.value,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        ).then(async r => {
            if (r.status == 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchAllVetCategories()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewVetCategory = () => {
    isAddNewCategoryDrawerVisible.value = true
    editCategoryDetailData.value = true
}

const editCategory = async data => {
    editCategoryDetailData.value = data
    isAddNewCategoryDrawerVisible.value = true
    isEditCategoryDrawerVisible.value = true
}

const getAllMainServicesList = async (data) => {
    try {
        const response = await fetchAllMainServicesList(data)
        if (response.status == 200) {
            servicesChoiceDataForAddCategory.value = response.data
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}
watch(fetchAllVetCategories)
watch(isAddNewVeterinaryCategoryDrawerVisible, (newValue, oldvalue) => {

    fetchAllVetCategories()

})
watch(isAddNewCategoryDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllVetCategories()
    }
})

watchEffect(() => {
    getAllMainServicesList()
    fetchAllVetCategories()
});

watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchAllVetCategories()
})

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Categories">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewVetCategory" :disabled="!canCreate">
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
                        <template #item.categoryImage="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.categoryImage ? 'tonal' : null"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.categoryImage" :src="item.raw.categoryImage"
                                        :rules="[requiredValidator]" />
                                    <span v-else>{{ avatarText(item.raw.categoryName) }}</span>
                                </VAvatar>
                            </div>
                        </template>

                        <template #item.categoryData="{ item }">
                            <!-- This route for reach add sub categoryData in categoryData -->
                            <RouterLink
                                :to="{ name: 'services-Veterinary-id', params: { id: item.raw.id }, query: { userId: route.query.userId ?? appConfig.USER_ID } }"
                                class="text-capitalize font-weight-medium">
                                {{ item.raw.categoryName }}
                            </RouterLink>
                        </template>

                        <!-- Created At -->
                        <template #item.createdAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.createdAt)
                                }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)" />
                        </template>


                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editCategory(item.raw)" :disabled="!canEdit">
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

                <AddNewVetCategoryDrawer v-if="isAddNewCategoryDrawerVisible"
                    v-model:isDrawerOpen="isAddNewCategoryDrawerVisible"
                    :categoryEditData="isEditCategoryDrawerVisible ? editCategoryDetailData : null"
                    :categories="categoryChoiceData" @facility-data="addNewUser" :userId="route.query.userId" />

            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this category?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteCategories">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>
        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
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
