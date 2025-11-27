"""
Django views using GPU Cloud API
Modified version of views.py that uses remote GPU processing
"""
import os
import shutil
from .forms import UploadFileForm
from .gpu_client import GPUAPIClient
from django.shortcuts import render, redirect
from django.http import FileResponse, Http404, HttpResponseRedirect
from django.conf import settings

def clean_cache(request):
    """Clean media cache directory"""
    media_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'media')
    if os.path.exists(media_path):
        shutil.rmtree(media_path)
    return HttpResponseRedirect('/')


def home(request):
    """Home page"""
    return render(request, 'home.html')


def upload(request):
    """
    Handle file upload and processing using GPU Cloud API
    """
    clean_cache(request)

    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            processing = form.cleaned_data['processing']
            file_type = form.cleaned_data['file_type']

            folder_name = "media"
            output_folder = "media/Output"

            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            # Save the uploaded file
            filepath = os.path.join('media', file.name)
            with open(filepath, 'wb+') as destination:
                for chunk in file.chunks():
                    destination.write(chunk)

            # Initialize GPU API client
            try:
                gpu_client = GPUAPIClient()

                # Check API health
                status = gpu_client.health_check()
                print(f"GPU API Status: {status}")

            except Exception as e:
                # Fallback to local processing if API is not available
                error_msg = f"GPU API not available: {e}. Configure GPU_API_URL in settings or environment."
                return render(request, 'upload.html', {
                    'form': form,
                    'error': error_msg
                })

            # Initialize the input path for the first process
            input_path = filepath
            extension = os.path.splitext(file.name)[1]

            try:
                for i, option in enumerate(processing):
                    # Generate a unique output path for each process
                    fname = f'output_{i}{extension}'
                    output_path = os.path.join(output_folder, fname)

                    if option == 'volleyball':
                        print(f"Processing volleyball detection via GPU API...")
                        gpu_client.process_volleyball(
                            video_path=input_path,
                            output_path=output_path,
                            confidence=0.2,
                            marker='circle',
                            color='yellow',
                            no_trace=False
                        )
                        input_path = output_path

                    elif option == 'action':
                        print(f"Processing action detection via GPU API...")
                        gpu_client.process_action(
                            file_path=input_path,
                            output_path=output_path,
                            confidence=0.5
                        )
                        input_path = output_path

                    elif option == 'player':
                        print(f"Processing player detection via GPU API...")
                        gpu_client.process_player(
                            file_path=input_path,
                            output_path=output_path,
                            confidence=0.7,
                            max_det=12
                        )
                        input_path = output_path

                    elif option == 'court':
                        print(f"Processing court detection via GPU API...")
                        gpu_client.process_court(
                            file_path=input_path,
                            output_path=output_path
                        )
                        input_path = output_path

                # Redirect to the results page
                request.session['final_output_path'] = output_path
                return redirect('volleyapp:result')

            except Exception as e:
                error_msg = f"Error processing video: {e}"
                print(error_msg)
                return render(request, 'upload.html', {
                    'form': form,
                    'error': error_msg
                })

    else:
        form = UploadFileForm()

    return render(request, 'upload.html', {'form': form})


def result(request):
    """Display processing results"""
    # Get the path of the processed file from the session
    file_path = request.session.get('final_output_path', 'default_value')
    return render(request, 'result.html', {'file_path': file_path})


def download(request, path):
    """Download processed file"""
    file_path = os.path.join(settings.MEDIA_ROOT, path)
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'), content_type='video/mp4')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        return response
    raise Http404
