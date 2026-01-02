<script setup>
//This file for filter subcategory for vertenary service type
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import { fetchAllCategoriesByServicesGlobal } from '@/apiServices/MainCategories/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewVeterinaryCategoryDrawer from '@/views/services/Veterinary/AddNewVeterinarySubCategoryDrawer.vue'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedCategory = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const vetSubCategoryData = ref('')
const subUserData = ref('')
const route = useRoute()
const snacMsg = ref('')
const snackbarColor = ref('success')
const isSnackbarVisible = ref(false)

const allSubCategories = ref([])
const allCategories = ref([])

vetSubCategoryData.value = JSON.parse(localStorage.getItem('vetSubCategoryData'))

subUserData.value = JSON.parse(localStorage.getItem('subUserData'))

const isAddNewVeterinarySubCategoryDrawerVisible = ref(false)
const isEditVeterinarySubCategoryDrawerVisible = ref(false)
const editVeterinarySubCategoryData = ref(null)
const isDeleteDialogVisible = ref(false)
const veterinarySubCategoryIdToDelete = ref(null)
const servicesChoiceData = ref([]);
const serviceIdForApi = ref()
const categoryIdForApi = ref()
const alreadyCalled = ref(false)

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create');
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
        key: 'subCategoryImage',
    },
    {
        title: 'Name',
        key: 'subcategoryName',
    },
    {
        title: 'Category',
        key: 'categoryData',
    },
    {
        title: 'CreatedAt',
        key: 'createdAt',
    },
    {
        title: 'UpdatedAt',
        key: 'updatedAt',
    },
    {
        title: 'Status',
        key: 'status'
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

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    categoryData: {
        required: true,
        type: String,
        default: () => ({}),
    },

})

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

const fetchSubCategoriesCategories = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/category/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,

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
            allSubCategories.value = response.data;
            if (!alreadyCalled.value) {
                assignSelectedCategory()
            }
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}

const fetchCategoriesByService = async () => {
    try {
        const response = await fetchAllCategoriesByServicesGlobal('veterinary', route.query.userId);
        if (response.status == 200) {
            allCategories.value = response.data
        }
    } catch (error) {
        console.error(error);
        // handleResponseError(error)
    }
}

const assignSelectedCategory = () => {
    if (allCategories.value.length !== 0) {
        let data = '';
        allCategories.value.forEach(element => {

            if (element.id == route.params.id) {
                data = element;
            }
        });

        if (data) {
            selectedCategory.value = data.id;
        }

        alreadyCalled.value = true;
    }
};

const fetchfilteredSubCategories = async () => {
    const response = await axios.post(`/api/auth/Service/Veterinary/category/filter/?categoryId=${categoryIdForApi.value}`, {
        services: serviceIdForApi.value
    },
        {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                "Content-Type": "application/json"
            }
        }
    )

    if (response.status == 200) {
        users.value = response.data.filteredData;
    }

}

const addNewVetCategory = () => {
    editVeterinarySubCategoryData.value = null
    isAddNewVeterinarySubCategoryDrawerVisible.value = true
}

const editUser = async data => {
    editVeterinarySubCategoryData.value = data
    isAddNewVeterinarySubCategoryDrawerVisible.value = true
    isEditVeterinarySubCategoryDrawerVisible.value = true
}

const confirmDelete = (id) => {
    veterinarySubCategoryIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteCategories = async id => {

    if (veterinarySubCategoryIdToDelete.value) {
        await axios.post(`/api/auth/Service/Veterinary/category/delete/?categoryId=${selectedCategory.value}`, {
            subcategoryId: veterinarySubCategoryIdToDelete.value,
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
                await fetchSubCategoriesCategories()
                fetchfilteredSubCategories()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError()
        })
    }

}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/category/switch/`, {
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
            fetchSubCategoriesCategories();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError()
    }
}

watch(fetchSubCategoriesCategories)
watch(fetchCategoriesByService)

watch(selectedCategory, (newValue, oldvalue) => {
    let data = allCategories.value.find(item => item.id == newValue);
    serviceIdForApi.value = data.services;
    categoryIdForApi.value = data.id;
    fetchfilteredSubCategories();

})

watch(isAddNewVeterinarySubCategoryDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        alreadyCalled.value = false;
        fetchfilteredSubCategories()
    }
})
watch([searchQuery, selectedPlan, selectedCategory, selectedStatus, options], () => {
    fetchSubCategoriesCategories()
})
</script>


<template>
    <section>
        <VRow>
            <VCol v-for="meta in userListMeta" :key="meta.title" cols="12" sm="6" lg="3">
                <VCard>
                    <VCardText class="d-flex justify-space-between">
                        <div>
                            <span>{{ meta.title }}</span>
                            <div class="d-flex align-center gap-2 my-1">
                                <h6 class="text-h4">
                                    {{ meta.stats }}
                                </h6>
                                <span :class="meta.percentage > 0 ? 'text-success' : 'text-error'">( {{ meta.percentage
                                    > 0 ? '+' : ''
                                }} {{ meta.percentage }}%)</span>
                            </div>
                            <span>{{ meta.subtitle }}</span>
                        </div>

                        <VAvatar rounded variant="tonal" :color="meta.color" :icon="meta.icon" />
                    </VCardText>
                </VCard>
            </VCol>

            <VCol cols="12">
                <VCard title="Search Filter">

                    <VDivider />

                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <!-- 👉 Export button -->
                        <AppSelect v-model="selectedCategory" placeholder="Select Category" :items="allCategories"
                            item-title="categoryName" item-value="id" />
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4"
                            style="padding-left: 178px !important;">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 9rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewVetCategory" :disabled="!canCreate">
                                Add New User
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">
                        <!-- User -->
                        <template #item.subCategoryImage="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.subCategoryImage ? 'tonal' : null" class="me-3">
                                    <VImg v-if="item.raw.subCategoryImage" :src="item.raw.subCategoryImage" />
                                    <!-- <span v-else>{{ avatarText(item.raw.fullname) }}</span> -->
                                </VAvatar>
                            </div>
                        </template>

                        <!-- 👉 subcategoryName -->
                        <template #item.subcategoryName="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.subcategoryName }}</span>

                        </template>

                        <!-- categoryName -->
                        <template #item.categoryData="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.categoryName }}</span>
                        </template>

                        <template #item.createdAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.createdAt }}</span>
                        </template>

                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
                        </template>


                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />

                        </template>

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editUser(item.raw)" :disabled="!canEdit">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn>

                            <VBtn icon variant="text" size="small" color="medium-emphasis">
                                <VIcon size="24" icon="tabler-dots-vertical" :disabled="!canViewOnly" />

                                <VMenu activator="parent">
                                    <VList>
                                        <VListItem
                                            :to="{ name: 'apps-user-subuser-id', params: { id: item.raw.id }, query: { userId: route.query.userId ?? appConfig.USER_ID } }">
                                            <template #prepend>
                                                <VIcon icon="tabler-eye" />
                                            </template>

                                            <VListItemTitle>
                                                View
                                            </VListItemTitle>
                                        </VListItem>

                                        <VListItem @click="editUser(item.raw)" :disabled="!canEdit">
                                            <template #prepend>
                                                <VIcon icon="tabler-pencil" />
                                            </template>
                                            <VListItemTitle>Edit</VListItemTitle>
                                        </VListItem>

                                        <VListItem @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                            <template #prepend>
                                                <VIcon icon="tabler-trash" />
                                            </template>
                                            <VListItemTitle>Delete</VListItemTitle>
                                        </VListItem>
                                    </VList>
                                </VMenu>
                            </VBtn>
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

                <!-- 👉 Add New User -->
                <AddNewVeterinaryCategoryDrawer v-if="isAddNewVeterinarySubCategoryDrawerVisible"
                    v-model:isDrawerOpen="isAddNewVeterinarySubCategoryDrawerVisible"
                    :vetSubCategoryData="isEditVeterinarySubCategoryDrawerVisible ? editVeterinarySubCategoryData : null"
                    :services="servicesChoiceData" :userId="route.query.userId" />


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
</style>