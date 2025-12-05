@extends('layouts.public')

@section('title', 'Descubrir Peticiones')

@section('content')

    <div class="container my-5">

        <h3 class="fw-bold mb-4">Peticiones recientes</h3>

        <div class="row g-4">

            @foreach($petitions as $petition)
                <div class="col-md-4">
                    <div class="petition-card p-3 shadow-sm rounded">

                        <div class="petition-topic mb-2">
                            {{ $petition->category->name ?? 'Sin categoría' }}
                        </div>

                        <h5 class="petition-title fw-bold">
                            {{ $petition->title }}
                        </h5>

                        <p class="petition-text text-muted">
                            {{ \Illuminate\Support\Str::limit($petition->description, 120) }}
                        </p>

                        @php
                            $img = $petition->files->first()->file_path ?? null;
                        @endphp

                        <img src="{{ $img ? asset('assets/images/petitions/' . $img) : asset('assets/no-image.jpg') }}"
                             class="petition-img rounded mb-3"
                             alt="Imagen de la petición"
                             style="width:100%; height:200px; object-fit:cover;">

                        <a href="{{ route('petitions.show', $petition->id) }}"
                           class="btn btn-danger w-100">
                            Leer más
                        </a>

                        <div class="petition-date text-muted small mt-2">
                            {{ optional($petition->created_at)->format('d/m/Y') ?? 'Sin fecha' }}

                        </div>

                    </div>
                </div>
            @endforeach

        </div>

        <div class="d-flex justify-content-center mt-4">
            {{ $petitions->links() }}
        </div>

    </div>

@endsection
