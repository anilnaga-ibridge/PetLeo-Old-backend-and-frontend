import appConfig from "@/services/appConfig";
import axios from "@axios";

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

export const addGroomingCategory = async (userId, data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/category/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateGroomingCategory = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/category/update/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteGroomingCategory = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/category/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllGroomingSubCategories = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/category/fetchAll/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchGroomingCategoryStatus = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/category/switch/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addGroomingService = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateGroomingService = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/update/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteGroomingService = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/delete/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllGroomingServices = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/fetchAll/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchGroomingServiceStatus = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/update/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addUpdateStaffGrooming = async (serviceDataId, data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/service/updateStaff/?pk=${serviceDataId}`,
      { staff: data },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addNewGroomer = async (userId, data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Groomer/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateGroomer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Groomer/update/?id=${data}`,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteGroomer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Groomer/delete/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllGroomers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Groomer/fetchAll/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchGroomerStatus = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Groomer/switch/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const createNewGroomingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/Booking/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateGoomingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/Booking/update/?id=${data}`,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteGroomingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Grooming/Booking/delete/?pk=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllGroomingBookings = async (data, userId) => {
  try {
    const requestData = { ...data };

    // If the user role is 'subuser', add 'subuserId' to the request data
    if (appConfig.user_role === "subuser") {
      requestData.userId = appConfig.SUBUSER_ID;
      requestData.role_id = appConfig.role_id;
    } else {
      requestData.userId = appConfig.USER_ID;
    }
    const response = await axios.post(
      `/api/auth/Service/Grooming/Booking/fetchAll/`,
      requestData,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
